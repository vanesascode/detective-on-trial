import json
from modulefinder import ModuleFinder
from pathlib import Path

import pytest

from detective_on_trial.agent.context import build_context
from detective_on_trial.case_reader import DATA, Request, load_requests, load_situation
from detective_on_trial.solutions import load_solutions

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
    all_evidence = load_situation(load_requests()[-1]).evidence
    later = [item for item in all_evidence if item.available_at > request_.requested_at]
    context = build_context(load_situation(request_))
    assert [
        item.evidence_id for item in later if item.title in context or item.content in context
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
    assert "detective_on_trial.case_reader" in finder.modules
    assert "detective_on_trial.solutions" not in finder.modules


def test_only_one_file_reads_the_solutions() -> None:
    readers = [
        file.name
        for file in PACKAGE.rglob("*.py")
        if "expected.json" in file.read_text(encoding="utf-8")
    ]
    assert readers == ["solutions.py"]
