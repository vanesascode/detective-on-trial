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
from openai import APIError, ContentFilterFinishReasonError, LengthFinishReasonError
from pydantic import BaseModel, ConfigDict, SecretStr, ValidationError

OPENROUTER_URL = "https://openrouter.ai/api/v1"
MODELS = ("openai/gpt-6-luna", "meta/muse-ember", "anthropic/claude-haiku-5.5")
REASONING_EFFORT = "low"
TIMEOUT_SECONDS = 15
# The first try is not counted: 3 in total.
MAX_RETRIES = 2

# Out of space, blocked by a filter, or a failure of the provider halfway.
BROKEN_FINISH_REASONS = ("length", "content_filter", "error")

RecordCall = Callable[[str, str, Decimal, float], None]


class ModelError(Exception):
    """The model could not be reached, after every retry."""


class UnusableAnswerError(Exception):
    """The model answered, but the answer is broken or lacks the fields it was asked for."""


class AnswerFields(BaseModel):
    """The fields that an answer must have. The API only accepts schemas that forbid any other."""

    model_config = ConfigDict(extra="forbid")


class ModelClient:
    def __init__(self, model_name: str, api_key: SecretStr, record_call: RecordCall) -> None:
        self._model_name = model_name
        self._record_call = record_call
        self._llm = ChatOpenAI(
            model=model_name,
            base_url=OPENROUTER_URL,
            api_key=api_key,
            reasoning_effort=REASONING_EFFORT,
            timeout=TIMEOUT_SECONDS,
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
            message = await llm.ainvoke(messages)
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
