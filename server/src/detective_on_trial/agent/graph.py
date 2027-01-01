"""The detective as a LangGraph graph.

announce -> agent <-> tools
              |
            decide
"""

# LangGraph does not declare all of its types.
# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false

import asyncio
from collections.abc import Callable, Sequence
from typing import Annotated, Any, Literal, Protocol, TypedDict

from langchain_core.language_models import LanguageModelInput
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import BaseTool, ToolException
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langgraph.types import RetryPolicy
from pydantic import Field

from detective_on_trial.agent import instructions
from detective_on_trial.agent.context import build_context, describe_request
from detective_on_trial.agent.tools import TOOLS, ArchiveAccess, Search
from detective_on_trial.case.case_reader import Situation
from detective_on_trial.services.model_client import AnswerFields, UnusableAnswerError

MAX_TOOL_USES = 6
TURN_SECONDS = 60
# Counting the first one.
MAX_ATTEMPTS = 3


class Decision(AnswerFields):
    # The reasoning goes first, so that the model thinks before it decides.
    reasoning: str = Field(description="Por qué, en 2 o 3 frases, con los artículos que importan")
    message: str = Field(description="Lo que le dices a la comisaria, en una o dos frases")
    decision: Literal["request_order", "keep_investigating", "drop_order"]
    hours: int = Field(description="Las horas que vale la orden, o 0 si no la pides")
    articles: list[str] = Field(description="Los artículos en que te basas, como REG-01")


# The steps that call the model.
ModelStep = Literal["announce", "agent", "decide"]


class Model(Protocol):
    async def reply(
        self, step: ModelStep, messages: LanguageModelInput, tools: Sequence[BaseTool] = ()
    ) -> AIMessage: ...

    async def fill_in[Fields: AnswerFields](
        self, step: ModelStep, messages: LanguageModelInput, fields: type[Fields]
    ) -> Fields: ...


class DetectiveInput(TypedDict):
    situation: Situation


class DetectiveState(DetectiveInput):
    announcement: str
    messages: Annotated[list[AnyMessage], add_messages]
    decision: Decision


OnStep = Callable[[str, dict[str, Any]], None]


async def work_on(situation: Situation, model: Model, search: Search, on_step: OnStep) -> Decision:
    """Work on one request until the decision. `on_step` receives what each step has added."""
    graph = _build_graph(model)
    added: dict[str, Any] = {}
    async with asyncio.timeout(TURN_SECONDS):
        async for update in graph.astream(
            {"situation": situation}, context=ArchiveAccess(search), stream_mode="updates"
        ):
            [(step, added)] = update.items()
            on_step(step, added)
    return added["decision"]


def start_conversation(situation: Situation) -> list[AnyMessage]:
    return [SystemMessage(instructions.INVESTIGATE), HumanMessage(build_context(situation))]


def draw_graph(model: Model) -> str:
    return _build_graph(model).get_graph().draw_ascii()


def _build_graph(model: Model):
    # The model can correct a wrong use of a tool. A search that fails is not its mistake: that
    # error leaves the step, and the retry policy runs it again.
    run_tools = ToolNode(TOOLS, handle_tool_errors=ToolException)

    async def announce(state: DetectiveState) -> dict[str, Any]:
        request = describe_request(state["situation"].request)
        reply = await model.reply(
            "announce", [SystemMessage(instructions.ANNOUNCE), HumanMessage(request)]
        )
        # The conversation starts here, without the announcement: it must not weigh on the decision.
        return {"announcement": reply.text, "messages": start_conversation(state["situation"])}

    async def agent(state: DetectiveState) -> dict[str, Any]:
        return {"messages": [await model.reply("agent", state["messages"], TOOLS)]}

    async def use_tools(state: DetectiveState) -> dict[str, Any]:
        reply = _last_reply(state)
        remaining_uses = MAX_TOOL_USES - _tool_uses(state)
        allowed_reply = reply.model_copy(update={"tool_calls": reply.tool_calls[:remaining_uses]})
        results = await run_tools.ainvoke({"messages": [allowed_reply]})
        # The API does not accept a call without its answer.
        refused = [
            ToolMessage("Ya no puedes usar más herramientas.", tool_call_id=call["id"])
            for call in reply.tool_calls[remaining_uses:]
        ]
        return {"messages": [*results["messages"], *refused]}

    async def decide(state: DetectiveState) -> dict[str, Any]:
        question = HumanMessage(instructions.DECIDE)
        return {"decision": await model.fill_in("decide", [*state["messages"], question], Decision)}

    def after_agent(state: DetectiveState) -> str:
        return "tools" if _last_reply(state).tool_calls else "decide"

    def after_tools(state: DetectiveState) -> str:
        return "agent" if _tool_uses(state) < MAX_TOOL_USES else "decide"

    retry_unusable_answer = RetryPolicy(max_attempts=MAX_ATTEMPTS, retry_on=UnusableAnswerError)
    builder = StateGraph(DetectiveState, input_schema=DetectiveInput, context_schema=ArchiveAccess)
    builder.add_node("announce", announce, retry_policy=retry_unusable_answer)
    builder.add_node("agent", agent, retry_policy=retry_unusable_answer)
    builder.add_node(
        "tools", use_tools, retry_policy=RetryPolicy(max_attempts=MAX_ATTEMPTS, retry_on=Exception)
    )
    builder.add_node("decide", decide, retry_policy=retry_unusable_answer)
    builder.add_edge(START, "announce")
    builder.add_edge("announce", "agent")
    builder.add_conditional_edges("agent", after_agent, ["tools", "decide"])
    builder.add_conditional_edges("tools", after_tools, ["agent", "decide"])
    builder.add_edge("decide", END)
    return builder.compile()


def _last_reply(state: DetectiveState) -> AIMessage:
    reply = state["messages"][-1]
    assert isinstance(reply, AIMessage)
    return reply


def _tool_uses(state: DetectiveState) -> int:
    return sum(isinstance(message, ToolMessage) for message in state["messages"])
