import asyncio
import sys
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import cast

import pytest
from fake_experiments import SOLUTIONS, FakeExperiments, saved_output
from langsmith import Client

from detective_on_trial import terminal
from detective_on_trial.evaluation import search_comparison
from detective_on_trial.evaluation.experiment import load_answers
from detective_on_trial.evaluation.search_comparison import (
    EMBEDDING_MODELS,
    SearchCase,
    list_cases,
    try_model,
)
from detective_on_trial.services.archive_search import EMBEDDING_MODEL

OTHER_FACT = "Droguería Montal: tienda de productos de limpieza."


def saved(*answers: tuple[str, list[str] | None]) -> FakeExperiments:
    """An experiment where each request made some searches, or failed."""
    experiments = FakeExperiments()
    experiments.add(
        "openai/gpt-6-luna",
        *[
            (request_id, None)
            if queries is None
            else (request_id, saved_output(SOLUTIONS[request_id], queries=queries))
            for request_id, queries in answers
        ],
    )
    return experiments


@pytest.fixture
def opened_models(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """An invented search: it finds the facts whose first word is in the query, in second place."""
    models: list[str] = []

    @asynccontextmanager
    async def open_archive(_database: Path, embedding_model: str) -> AsyncGenerator[None]:
        models.append(embedding_model)
        yield

    async def find_facts(_session: None, query: str) -> list[str]:
        return [OTHER_FACT, f"{query}: lo que se sabe."]

    monkeypatch.setattr(search_comparison, "open_archive", open_archive)
    monkeypatch.setattr(search_comparison, "find_facts", find_facts)
    return models


def test_only_the_answered_requests_that_need_a_fact_are_compared() -> None:
    client = saved(("REQ-01", ["El Cormorán"]), ("REQ-02", None), ("REQ-09", ["Teo"]))
    assert list_cases(asyncio.run(load_answers(cast(Client, client)))) == [
        SearchCase(request_id="REQ-01", need="El Cormorán: ", queries=["El Cormorán"])
    ]


def test_a_model_is_scored_with_the_best_place_of_each_fact(opened_models: list[str]) -> None:
    cases = [
        SearchCase(request_id="REQ-01", need="El Cormorán: ", queries=["Teo", "El Cormorán"]),
        SearchCase(request_id="REQ-02", need="La Gaviota: ", queries=["Teo"]),
        SearchCase(request_id="REQ-03", need="Nébel: ", queries=[]),
    ]
    scores = asyncio.run(try_model("a-model", cases))
    assert opened_models == ["a-model"]
    assert scores.places == [2, None, None]
    assert scores.seconds is not None


@pytest.mark.usefixtures("opened_models")
def test_the_terminal_shows_a_row_for_each_model_and_what_it_missed(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    client = saved(("REQ-01", ["El Cormorán"]), ("REQ-02", ["Teo"]))
    monkeypatch.setattr(terminal, "connect_to_langsmith", lambda: client)
    monkeypatch.setattr(sys, "argv", ["compare-searches"])
    terminal.compare_searches()
    lines = [" ".join(line.split()) for line in capsys.readouterr().out.splitlines()]
    for model in EMBEDDING_MODELS:
        name = model.split("/")[-1]
        assert any(line.startswith(f"{name} 1 de 2 2,0 ") for line in lines)
        assert f"{name}: REQ-02 (La Gaviota)" in lines


def test_without_searches_it_says_what_to_do_first(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(terminal, "connect_to_langsmith", lambda: FakeExperiments())
    monkeypatch.setattr(sys, "argv", ["compare-searches"])
    with pytest.raises(SystemExit):
        terminal.compare_searches()
    assert "Lanza antes evaluate-model" in capsys.readouterr().err


def test_the_model_in_use_is_one_of_the_compared() -> None:
    assert EMBEDDING_MODEL in EMBEDDING_MODELS
