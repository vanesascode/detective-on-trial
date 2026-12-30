import asyncio
import time
from collections.abc import Callable, Sequence
from decimal import Decimal
from typing import Any

from langchain_core.language_models import LanguageModelInput
from langchain_core.messages import AIMessage
from langchain_core.runnables import Runnable
from langchain_core.tools import BaseTool
from langchain_core.utils.function_calling import convert_to_openai_tool
from langchain_openai import ChatOpenAI
from openai import APIError, ContentFilterFinishReasonError, LengthFinishReasonError, OpenAI
from pydantic import BaseModel, ConfigDict, SecretStr, ValidationError

OPENROUTER_URL = "https://openrouter.ai/api/v1"
# The models to evaluate, each one with its reasoning effort: one line, one evaluation.
# The first one is the one that plays. ADR-006 says why.
# To try another, add a line. Not every model accepts every effort: muse-ember has no "none".
MODELS = [
    {"model": "openai/gpt-6-luna", "effort": "none"},
    {"model": "openai/gpt-6-luna", "effort": "low"},
    {"model": "meta/muse-ember", "effort": "minimal"},
    {"model": "anthropic/claude-haiku-5.5", "effort": "none"},
]
# For the whole call. The timeout of the library (inside ChatOpenAI()) only counts the silence: it starts again each time
# that something arrives, and a call that got stuck lasted 58 seconds.
TIMEOUT_SECONDS = 15

# The first try is not counted: 3 in total.
MAX_RETRIES = 2

# Out of space, blocked by a filter, or a failure of the provider halfway.
BROKEN_FINISH_REASONS = ("length", "content_filter", "error")

RecordCall = Callable[[str, str, Decimal, float], None]


class ModelError(Exception):
    """The model could not be reached, after every retry."""


class UnusableAnswerError(Exception):
    """The answer is broken, lacks the fields it was asked for or takes too long. It can be asked again."""


class AnswerFields(BaseModel):
    """The fields that an answer must have. The API only accepts schemas that forbid any other."""

    model_config = ConfigDict(extra="forbid")


class Price(BaseModel):
    """What one token costs, in dollars."""

    prompt: Decimal
    completion: Decimal


def read_price(model_name: str, api_key: SecretStr) -> Price:
    """The current price, from the public list of OpenRouter. It is free."""
    try:
        with OpenAI(
            base_url=OPENROUTER_URL, api_key=api_key.get_secret_value(), timeout=TIMEOUT_SECONDS
        ) as client:
            for model in client.models.list():
                if model.id == model_name:
                    return Price.model_validate((model.model_extra or {}).get("pricing"))
    except (APIError, ValidationError) as error:
        raise ModelError(f"No se puede leer el precio de {model_name}: {error}") from error
    raise ModelError(f"{model_name} no está en la lista de precios de OpenRouter")


class ModelClient:
    def __init__(
        self,
        model_name: str,
        api_key: SecretStr,
        record_call: RecordCall,
        reasoning_effort: str | None = None,
    ) -> None:
        # Without one, the first that the list gives to this model: not every model accepts the same.
        efforts = [entry["effort"] for entry in MODELS if entry["model"] == model_name]
        self._model_name = model_name
        self._record_call = record_call
        self._llm = ChatOpenAI(
            model=model_name,
            base_url=OPENROUTER_URL,
            api_key=api_key,
            reasoning_effort=reasoning_effort or efforts[0],
            max_retries=MAX_RETRIES,
            # Only providers that support everything the call asks for, like tools or fixed fields.
            extra_body={"provider": {"require_parameters": True}},
        )

    async def reply(
        self, step: str, messages: LanguageModelInput, tools: Sequence[BaseTool] = ()
    ) -> AIMessage:
        if not tools:
            return await self._call(step, self._llm, messages)
        offered = [convert_to_openai_tool(tool) for tool in tools]
        return await self._call(step, self._llm.bind(tools=offered), messages)

    async def fill_in[Fields: AnswerFields](
        self, step: str, messages: LanguageModelInput, fields: type[Fields]
    ) -> Fields:
        # A plain schema, and not the class: with the class, the library checks the answer itself,
        # and when it is no use, it raises an error that does not say what the call cost.
        schema = {
            "name": fields.__name__,
            "strict": True,
            "schema": fields.model_json_schema(),
        }
        llm = self._llm.bind(response_format={"type": "json_schema", "json_schema": schema})
        message = await self._call(step, llm, messages)
        try:
            return fields.model_validate_json(message.text)
        except ValidationError as error:
            raise UnusableAnswerError(f"{self._model_name} ha contestado sin los campos") from error

    async def _call(
        self,
        step: str,
        llm: Runnable[LanguageModelInput, AIMessage],
        messages: LanguageModelInput,
    ) -> AIMessage:
        start = time.monotonic()
        try:
            async with asyncio.timeout(TIMEOUT_SECONDS):
                message = await llm.ainvoke(messages)
        except TimeoutError as error:
            raise UnusableAnswerError(f"{self._model_name} ha tardado demasiado") from error
        except (LengthFinishReasonError, ContentFilterFinishReasonError) as error:
            cut_usage = error.completion.usage if error.completion else None
            self._record(step, cut_usage.model_dump() if cut_usage else {}, start)
            raise UnusableAnswerError(
                f"{self._model_name} ha dejado la respuesta a medias"
            ) from error
        except APIError as error:
            raise ModelError(f"{self._model_name} no ha contestado: {error}") from error
        # OpenRouter can report a failure inside a reply that looks correct, with code 200. The
        # library does not ask again, and raises one of these when it cannot read the reply.
        except (ValueError, TypeError, LookupError, AttributeError) as error:
            raise UnusableAnswerError(
                f"{self._model_name} ha dado una respuesta que no se puede leer: {error}"
            ) from error
        usage: dict[str, Any] = message.response_metadata.get("token_usage") or {}
        finish_reason = message.response_metadata.get("finish_reason")
        # Otherwise, a broken request for a tool looks the same as not needing any.
        if finish_reason in BROKEN_FINISH_REASONS or message.invalid_tool_calls:
            # A failure of the provider may come without its cost.
            if "cost" in usage:
                self._record(step, usage, start)
            raise UnusableAnswerError(f"{self._model_name} ha dejado la respuesta a medias")
        self._record(step, usage, start)
        return message

    def _record(self, step: str, usage: dict[str, Any], start: float) -> None:
        if "cost" not in usage:
            raise ModelError("OpenRouter no ha dicho cuánto ha costado la llamada")
        self._record_call(
            step, self._model_name, Decimal(str(usage["cost"])), time.monotonic() - start
        )
