import asyncio
from decimal import Decimal
from types import SimpleNamespace
from typing import Any, cast

import pytest
from fake_langsmith import API_KEY, FakeLangSmith, serve
from fake_model import DECISION, FakeModel, asks_for
from langchain_core.messages import AIMessage
from langsmith import Client

from detective_on_trial.agent.graph import Decision
from detective_on_trial.case.case_reader import Request, load_requests
from detective_on_trial.case.solutions import load_solutions
from detective_on_trial.evaluation.experiment import (
    Target,
    create_target,
    evaluate_answer,
    run_experiment,
    upload_dataset,
)
from detective_on_trial.services.model_client import RecordCall
from detective_on_trial.services.spending_tracker import SpendingLimitError, SpendingTracker

FACT = "El Cormorán: barco vivienda amarrado en el Muelle Viejo."
MODEL_NAME = "openai/gpt-6-luna"


class FakeSpendingTracker:
    def __init__(self, at_the_limit: bool = False) -> None:
        self._at_the_limit = at_the_limit
        self.steps: list[str] = []

    def check_limit(self) -> None:
        if self._at_the_limit:
            raise SpendingLimitError("Se ha llegado al límite de este mes")

    def record_call(self, step: str, _model_name: str, _cost: Decimal, _seconds: float) -> None:
        self.steps.append(step)


class FakeDatasets:
    """The part of the LangSmith client that uploads a dataset."""

    def __init__(self) -> None:
        self.examples: list[dict[str, Any]] = []
        self.created = 0

    def has_dataset(self, *, dataset_name: str) -> bool:
        return self.created > 0

    def create_dataset(self, _dataset_name: str, *, description: str) -> None:
        self.created += 1

    def list_examples(self, *, dataset_name: str) -> list[SimpleNamespace]:
        return [SimpleNamespace(id=place, **it) for place, it in enumerate(self.examples)]

    def create_examples(self, *, dataset_name: str, examples: list[dict[str, Any]]) -> None:
        self.examples += examples

    def update_examples(self, *, dataset_name: str, updates: list[dict[str, Any]]) -> None:
        for update in updates:
            self.examples[update.pop("id")] = update


def target_with(*models: FakeModel, spending_tracker: FakeSpendingTracker | None = None) -> Target:
    """Each request gets the next model. Every one costs 0.003 dollars."""
    remaining = list(models)

    def create_model(record_call: RecordCall) -> FakeModel:
        record_call("announce", MODEL_NAME, Decimal("0.001"), 1.5)
        record_call("decide", MODEL_NAME, Decimal("0.002"), 1.5)
        return remaining.pop(0)

    async def search(query: str) -> list[str]:
        return [FACT]

    tracker = spending_tracker or FakeSpendingTracker()
    return create_target(create_model, search, cast(SpendingTracker, tracker))


def model_that_decides(decision: Decision = DECISION) -> FakeModel:
    search = asks_for(("search_archive", {"query": "El Cormorán"}))
    return FakeModel([search, AIMessage("Ya está.")], [decision])


def examples(count: int) -> list[dict[str, Any]]:
    return [
        {
            "inputs": {"request": request.model_dump(mode="json")},
            "outputs": solution.model_dump(mode="json"),
        }
        for request, solution in zip(load_requests(), load_solutions(), strict=True)
    ][:count]


def test_uploads_the_twelve_requests_only_once() -> None:
    datasets = FakeDatasets()
    upload_dataset(cast(Client, datasets))
    upload_dataset(cast(Client, datasets))
    assert datasets.created == 1
    assert datasets.examples == examples(12)


def test_uploads_what_was_missing_after_a_cut() -> None:
    datasets = FakeDatasets()
    datasets.created = 1
    datasets.examples = examples(12)[:5]
    upload_dataset(cast(Client, datasets))
    assert datasets.examples == examples(12)


@pytest.mark.parametrize("field", ["inputs", "outputs"])
def test_a_corrected_request_or_solution_replaces_the_uploaded_one(field: str) -> None:
    datasets = FakeDatasets()
    datasets.created = 1
    datasets.examples = examples(12)
    if field == "inputs":
        datasets.examples[11]["inputs"]["request"]["story"] = "old"
    else:
        datasets.examples[11]["outputs"]["hours"] = 1
    assert upload_dataset(cast(Client, datasets)) == ["REQ-12"]
    assert datasets.examples == examples(12)
    assert upload_dataset(cast(Client, datasets)) == []


def test_the_inputs_of_an_example_are_only_the_request() -> None:
    datasets = FakeDatasets()
    upload_dataset(cast(Client, datasets))
    for example in datasets.examples:
        assert example["inputs"].keys() == {"request"}
        assert example["inputs"]["request"].keys() == Request.model_fields.keys()


def test_the_target_gives_the_decision_the_searches_and_the_cost() -> None:
    spending_tracker = FakeSpendingTracker()
    target = target_with(model_that_decides(), spending_tracker=spending_tracker)
    output = asyncio.run(target(examples(1)[0]["inputs"]))
    assert output["decision"] == "keep_investigating"
    assert output["articles"] == ["REG-01", "REG-05"]
    assert output["queries"] == ["El Cormorán"]
    assert output["facts_found"] == [FACT]
    assert output["cost"] == pytest.approx(0.003)
    assert spending_tracker.steps == ["announce", "decide"]


def test_at_the_limit_the_target_calls_no_model() -> None:
    spending_tracker = FakeSpendingTracker(at_the_limit=True)
    model = model_that_decides()
    target = target_with(model, spending_tracker=spending_tracker)
    with pytest.raises(SpendingLimitError):
        asyncio.run(target(examples(1)[0]["inputs"]))
    assert model.steps == []
    assert spending_tracker.steps == []


@pytest.mark.parametrize(
    ("changes", "comment"),
    [
        ({"hours": 72}, "Fallan las horas: 72 en lugar de 67"),
        (
            {"decision": "drop_order"},
            "Falla la decisión: drop_order en lugar de request_order",
        ),
        ({}, None),
    ],
)
def test_the_score_says_what_was_wrong(changes: dict[str, Any], comment: str | None) -> None:
    solution = examples(12)[-1]["outputs"]
    results = evaluate_answer({**solution, "facts_found": [], **changes}, solution)["results"]
    assert results[0] == {"key": "right_answer", "score": comment is None, "comment": comment}


def test_the_answers_come_in_the_order_of_the_case() -> None:
    langsmith = FakeLangSmith(examples(3)[::-1])
    target = target_with(*[model_that_decides() for _ in range(3)])
    with serve(langsmith) as client:
        result = asyncio.run(run_experiment(client, MODEL_NAME, "none", target, repetitions=1))
    request_ids = [answer.solution.request_id for answer in result.answers]
    assert request_ids == ["REQ-01", "REQ-02", "REQ-03"]


def test_an_experiment_with_a_right_a_wrong_and_a_failed_request() -> None:
    langsmith = FakeLangSmith(examples(3))
    failing_model = FakeModel([RuntimeError("Sin conexión")])
    target = target_with(model_that_decides(), model_that_decides(), failing_model)
    with serve(langsmith) as client:
        result = asyncio.run(run_experiment(client, MODEL_NAME, "none", target, repetitions=1))
    assert [answer.output is not None for answer in result.answers] == [True, True, False]
    assert [answer.failure for answer in result.answers] == [
        None,
        None,
        "RuntimeError('Sin conexión')",
    ]
    assert langsmith.experiment["name"].startswith("gpt-6-luna-none-")
    assert langsmith.experiment["extra"]["metadata"]["model"] == MODEL_NAME
    assert langsmith.experiment["extra"]["metadata"]["reasoning_effort"] == "none"
    assert langsmith.scores("right_answer") == [1, 0]
    assert langsmith.scores("accuracy") == [0.5]
    assert langsmith.scores("shortfall") == [1]
    assert langsmith.scores("unanswered") == [1]
    assert langsmith.scores("llm_cost") == [pytest.approx(0.006)]
    # The steps of the detective are sent too, and with the same key.
    assert '"name":"decide"' in langsmith.received
    assert langsmith.api_keys == {API_KEY}
