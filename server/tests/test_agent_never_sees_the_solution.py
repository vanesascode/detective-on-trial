import asyncio
import json
from modulefinder import ModuleFinder
from pathlib import Path

import pytest
from fake_model import FakeModel, asks_for
from langchain_core.messages import AIMessage

from detective_on_trial.agent.context import build_context
from detective_on_trial.agent.graph import work_on
from detective_on_trial.case.case_reader import (
    DATA,
    Evidence,
    Request,
    load_archive,
    load_requests,
    load_situation,
)
from detective_on_trial.case.solutions import load_solutions

SOURCE = Path(__file__).parents[1] / "src"
PACKAGE = SOURCE / "detective_on_trial"

every_request = pytest.mark.parametrize(
    "request_", load_requests(), ids=lambda request: request.request_id
)


def solution_sentences() -> list[str]:
    return [
        sentence
        for solution in load_solutions()
        for text in (solution.reason, solution.missing or "", solution.tests)
        for sentence in text.strip(".").split(". ")
        if sentence
    ]


def later_evidence(request: Request) -> list[Evidence]:
    all_evidence = load_situation(load_requests()[-1]).evidence
    return [item for item in all_evidence if item.available_at > request.requested_at]


@every_request
def test_the_context_has_no_sentence_of_any_solution(request_: Request) -> None:
    context = build_context(load_situation(request_))
    assert [sentence for sentence in solution_sentences() if sentence in context] == []


@every_request
def test_the_context_has_no_decision_of_any_solution(request_: Request) -> None:
    context = build_context(load_situation(request_))
    assert {item.decision for item in load_solutions() if item.decision in context} == set()


@every_request
def test_the_context_has_no_later_evidence(request_: Request) -> None:
    context = build_context(load_situation(request_))
    assert [
        item.evidence_id
        for item in later_evidence(request_)
        if item.title in context or item.content in context
    ] == []


@every_request
def test_the_context_has_no_fact_of_the_archive(request_: Request) -> None:
    facts = [item["fact"] for item in json.loads((DATA / "archive.json").read_bytes())]
    context = build_context(load_situation(request_))
    assert facts
    assert [fact for fact in facts if fact in context] == []


def test_the_agent_does_not_use_the_solutions() -> None:
    finder = ModuleFinder(path=[str(SOURCE)])
    for file in (PACKAGE / "agent").rglob("*.py"):
        finder.import_hook(".".join(file.relative_to(SOURCE).with_suffix("").parts))
    assert "detective_on_trial.case.case_reader" in finder.modules
    assert "detective_on_trial.case.solutions" not in finder.modules


def test_only_one_file_reads_the_solutions() -> None:
    readers = [
        file.name
        for file in PACKAGE.rglob("*.py")
        if "expected.json" in file.read_text(encoding="utf-8")
    ]
    assert readers == ["solutions.py"]


@every_request
def test_nothing_the_model_receives_in_a_turn_has_the_solution_or_later_evidence(
    request_: Request,
) -> None:
    async def search(query: str) -> list[str]:
        return load_archive()

    situation = load_situation(request_)
    model = FakeModel([asks_for(("search_archive", {"query": "todo"})), AIMessage("Ya está.")])
    asyncio.run(work_on(situation, model, search, lambda _step, _added: None))
    messages = [message.text for received in model.received for message in received]
    everything = "\n".join([*messages, *model.received_forms])
    assert load_archive()[0] in everything
    assert "Una sola cosa, con pocas palabras" in everything
    assert "Las horas que vale la orden" in everything
    assert [sentence for sentence in solution_sentences() if sentence in everything] == []
    assert [
        item.evidence_id
        for item in later_evidence(request_)
        if item.title in everything or item.content in everything
    ] == []
