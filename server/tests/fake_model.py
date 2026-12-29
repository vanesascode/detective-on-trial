import json
from collections.abc import Sequence
from typing import Any

from langchain_core.language_models import LanguageModelInput
from langchain_core.messages import AIMessage, BaseMessage, ToolCall
from langchain_core.tools import BaseTool
from langchain_core.utils.function_calling import convert_to_openai_tool

from detective_on_trial.agent.graph import Decision
from detective_on_trial.services.model_client import AnswerFields

ANNOUNCEMENT = "Comisaria, quiero entrar en el Cormorán."
DECISION = Decision(
    reasoning="Bruno vive en ese barco, y un testigo no basta.",
    message="Al final no voy. Sigo investigando.",
    decision="keep_investigating",
    hours=0,
    articles=["REG-01", "REG-05"],
)


class FakeModel:
    """Announces, gives the prepared replies and then the prepared decisions. It costs nothing."""

    def __init__(
        self,
        replies: Sequence[AIMessage | Exception],
        decisions: Sequence[Decision | Exception] = (DECISION,),
        announcements: Sequence[AIMessage | Exception] = (AIMessage(ANNOUNCEMENT),),
    ) -> None:
        self._replies = [*announcements, *replies]
        self._decisions = list(decisions)
        self.received: list[list[BaseMessage]] = []
        self.received_forms: list[str] = []
        self.steps: list[str] = []
        self.times_decided = 0

    async def reply(
        self, step: str, messages: LanguageModelInput, tools: Sequence[BaseTool] = ()
    ) -> AIMessage:
        self._note(step, messages)
        self._note_forms(*(convert_to_openai_tool(tool) for tool in tools))
        reply = self._replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply

    async def fill_in[Fields: AnswerFields](
        self, step: str, messages: LanguageModelInput, fields: type[Fields]
    ) -> Fields:
        self._note(step, messages)
        self._note_forms(fields.model_json_schema())
        self.times_decided += 1
        decision = self._decisions.pop(0)
        if isinstance(decision, Exception):
            raise decision
        assert isinstance(decision, fields)
        return decision

    def _note(self, step: str, messages: LanguageModelInput) -> None:
        self.steps.append(step)
        assert isinstance(messages, list)
        self.received.append([item for item in messages if isinstance(item, BaseMessage)])

    def _note_forms(self, *forms: dict[str, Any]) -> None:
        """The descriptions of the tools and of the answer fields, which the model also reads."""
        self.received_forms += [json.dumps(form, ensure_ascii=False) for form in forms]


def asks_for(*calls: tuple[str, dict[str, Any]], turn: int = 0) -> AIMessage:
    return AIMessage(
        "",
        tool_calls=[
            ToolCall(name=name, args=arguments, id=f"call-{turn}-{number}")
            for number, (name, arguments) in enumerate(calls)
        ],
    )
