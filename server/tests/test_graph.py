import asyncio
from collections.abc import Sequence
from typing import Any

import pytest
from fake_model import ANNOUNCEMENT, DECISION, FakeModel, asks_for
from langchain_core.language_models import LanguageModelInput
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import BaseTool
from langchain_core.utils.function_calling import convert_to_openai_tool

from detective_on_trial.agent import graph
from detective_on_trial.agent.graph import Decision, work_on
from detective_on_trial.agent.tools import TOOLS
from detective_on_trial.case.case_reader import load_requests, load_situation
from detective_on_trial.services.model_client import ModelError, UnusableAnswerError

SEARCH = ("search_archive", {"query": "El Cormorán"})
FACT = "El Cormorán: barco vivienda."
READY = AIMessage("Ya lo tengo claro.")
UNUSABLE = UnusableAnswerError("sin los campos")


class FakeSearch:
    def __init__(self, failures: int = 0) -> None:
        self.queries: list[str] = []
        self._failures = failures

    async def __call__(self, query: str) -> list[str]:
        self.queries.append(query)
        if len(self.queries) <= self._failures:
            raise RuntimeError("the search is down")
        return [FACT] * 5


def work(
    model: graph.Model, search: FakeSearch | None = None
) -> tuple[Decision, list[tuple[str, dict[str, Any]]]]:
    steps: list[tuple[str, dict[str, Any]]] = []
    situation = load_situation(load_requests()[0])
    decision = asyncio.run(
        work_on(
            situation,
            model,
            search or FakeSearch(),
            lambda step, added: steps.append((step, added)),
        )
    )
    return decision, steps


def tool_messages(steps: list[tuple[str, dict[str, Any]]]) -> list[ToolMessage]:
    return [message for step, added in steps if step == "tools" for message in added["messages"]]


def test_it_announces_searches_and_decides() -> None:
    search = FakeSearch()
    model = FakeModel([asks_for(SEARCH), READY])
    decision, steps = work(model, search)
    assert decision == DECISION
    assert [step for step, _ in steps] == ["announce", "agent", "tools", "agent", "decide"]
    assert steps[0][1]["announcement"] == ANNOUNCEMENT
    assert search.queries == ["El Cormorán"]
    assert FACT in model.received[-1][-3].text
    assert model.steps == ["announce", "agent", "agent", "decide"]


def test_the_announcement_is_made_with_the_request_alone_and_then_forgotten() -> None:
    model = FakeModel([READY])
    work(model)
    announced_with = "\n".join(message.text for message in model.received[0])
    assert "El Cormorán" in announced_with
    assert "REG-01" not in announced_with
    assert all(
        ANNOUNCEMENT not in item.text for messages in model.received[1:] for item in messages
    )


def test_after_six_uses_it_decides_with_what_it_has() -> None:
    search = FakeSearch()
    model = FakeModel([asks_for(SEARCH, turn=turn) for turn in range(20)])
    decision, _ = work(model, search)
    assert len(search.queries) == 6
    assert decision == DECISION


def test_asking_for_eight_at_once_runs_six_and_answers_all() -> None:
    search = FakeSearch()
    _, steps = work(FakeModel([asks_for(*[SEARCH] * 8)]), search)
    messages = tool_messages(steps)
    assert len(search.queries) == 6
    assert [message.tool_call_id for message in messages] == [f"call-0-{n}" for n in range(8)]
    assert all("no puedes usar más" in message.text for message in messages[6:])


def test_a_search_that_fails_twice_is_tried_again() -> None:
    search = FakeSearch(failures=2)
    decision, _ = work(FakeModel([asks_for(SEARCH), READY]), search)
    assert len(search.queries) == 3
    assert decision == DECISION


def test_it_does_not_decide_when_it_cannot_search() -> None:
    search = FakeSearch(failures=99)
    model = FakeModel([asks_for(SEARCH), READY])
    with pytest.raises(RuntimeError, match="the search is down"):
        work(model, search)
    assert len(search.queries) == 3
    assert model.times_decided == 0


@pytest.mark.parametrize(
    ("call", "warning"),
    [
        (("calculate_hours", {"order_type": "search"}), "hay que decir si vive alguien"),
        (("calculate_hours", {"order_type": "party"}), "order_type"),
        (("open_door", {"door": "1"}), "open_door"),
    ],
    ids=["missing data", "wrong data", "unknown tool"],
)
def test_the_model_is_told_when_it_uses_a_tool_wrongly(
    call: tuple[str, dict[str, Any]], warning: str
) -> None:
    decision, steps = work(FakeModel([asks_for(call), READY]))
    [message] = tool_messages(steps)
    assert message.status == "error"
    assert warning in message.text
    assert decision == DECISION


def test_an_answer_without_the_fields_is_asked_for_again() -> None:
    model = FakeModel([READY], [UNUSABLE, UNUSABLE, DECISION])
    decision, _ = work(model)
    assert decision == DECISION
    assert model.times_decided == 3


def test_it_gives_up_after_three_answers_without_the_fields() -> None:
    model = FakeModel([READY], [UNUSABLE] * 4)
    with pytest.raises(UnusableAnswerError):
        work(model)
    assert model.times_decided == 3


def test_a_broken_reply_is_asked_for_again_and_does_not_skip_the_search() -> None:
    search = FakeSearch()
    model = FakeModel([UNUSABLE, UNUSABLE, asks_for(SEARCH), READY])
    decision, _ = work(model, search)
    assert decision == DECISION
    assert search.queries == ["El Cormorán"]
    assert model.steps == ["announce", "agent", "agent", "agent", "agent", "decide"]


def test_it_does_not_decide_after_three_broken_replies() -> None:
    model = FakeModel([UNUSABLE] * 4)
    with pytest.raises(UnusableAnswerError):
        work(model)
    assert model.steps == ["announce", "agent", "agent", "agent"]


def test_a_broken_announcement_is_asked_for_again() -> None:
    model = FakeModel([READY], announcements=[UNUSABLE, AIMessage(ANNOUNCEMENT)])
    _, steps = work(model)
    assert steps[0][1]["announcement"] == ANNOUNCEMENT


def test_a_model_that_cannot_be_reached_is_not_asked_again_here() -> None:
    model = FakeModel([READY], [ModelError("down")] * 4)
    with pytest.raises(ModelError):
        work(model)
    assert model.times_decided == 1


def test_a_turn_that_takes_too_long_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    class SlowModel(FakeModel):
        async def reply(
            self, step: str, messages: LanguageModelInput, tools: Sequence[BaseTool] = ()
        ) -> AIMessage:
            await asyncio.sleep(30)
            return READY

    monkeypatch.setattr(graph, "TURN_SECONDS", 0.05)
    with pytest.raises(TimeoutError):
        work(SlowModel([]))


def test_the_model_does_not_see_the_access_to_the_archive() -> None:
    search, _ = (convert_to_openai_tool(tool)["function"]["parameters"] for tool in TOOLS)
    assert list(search["properties"]) == ["query"]
