import asyncio
import sys
from typing import Any, cast

import pytest
from fake_experiments import SOLUTIONS, FakeExperiments, saved_output
from langsmith import Client

from detective_on_trial import terminal
from detective_on_trial.evaluation.experiment import load_experiments, pick_latest

LUNA, EMBER, HAIKU = "openai/gpt-6-luna", "meta/muse-ember", "anthropic/claude-haiku-5.5"


def answer(request_id: str, **changes: Any) -> tuple[str, dict[str, Any]]:
    return request_id, saved_output(SOLUTIONS[request_id], **changes)


def compare(
    experiments: FakeExperiments,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> list[str]:
    monkeypatch.setattr(terminal, "connect_to_langsmith", lambda: experiments)
    monkeypatch.setattr(sys, "argv", ["compare-models"])
    terminal.compare_models()
    return [" ".join(line.split()) for line in capsys.readouterr().out.splitlines()]


def test_reads_the_answers_that_still_have_their_example() -> None:
    client = FakeExperiments()
    client.add(LUNA, answer("REQ-01"), ("REQ-02", None), ("deleted", answer("REQ-03")[1]))
    [experiment] = asyncio.run(load_experiments(cast(Client, client)))
    assert experiment.model == LUNA
    request_ids = [answer.solution.request_id for answer in experiment.answers]
    assert request_ids == ["REQ-01", "REQ-02"]
    assert [answer.output is None for answer in experiment.answers] == [False, True]


def test_each_model_is_compared_with_its_latest_experiment_with_the_current_search() -> None:
    client = FakeExperiments()
    client.add(EMBER, answer("REQ-01"))
    client.add(LUNA, answer("REQ-01"))
    client.add(LUNA, answer("REQ-01", hours=24))
    client.add(LUNA, answer("REQ-01", hours=12), embedding_model="another")
    latest = pick_latest(asyncio.run(load_experiments(cast(Client, client))))
    outputs = [(experiment.model, experiment.answers[0].output) for experiment in latest]
    assert [(model, output and output.hours) for model, output in outputs] == [
        (LUNA, 24),
        (EMBER, SOLUTIONS["REQ-01"].hours),
    ]


@pytest.mark.parametrize(
    "useless",
    [[answer("REQ-01")], [answer("REQ-01"), ("REQ-02", None), ("REQ-03", None)]],
    ids=["cut", "less than half answered"],
)
def test_an_evaluation_that_went_wrong_does_not_replace_the_good_one(
    useless: list[tuple[str, dict[str, Any] | None]],
) -> None:
    client = FakeExperiments()
    client.add(LUNA, answer("REQ-01"), answer("REQ-02"), answer("REQ-03"))
    client.add(LUNA, *useless)
    [experiment] = pick_latest(asyncio.run(load_experiments(cast(Client, client))))
    assert [it.output is None for it in experiment.answers] == [False, False, False]


def test_an_evaluation_launched_from_the_website_is_ignored() -> None:
    client = FakeExperiments()
    client.add(LUNA, answer("REQ-01"))
    client.add_from_the_website()
    [experiment] = asyncio.run(load_experiments(cast(Client, client)))
    assert experiment.model == LUNA


def test_the_same_model_with_another_effort_has_its_own_column(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    client = FakeExperiments()
    client.add(LUNA, answer("REQ-01"), reasoning_effort="low")
    client.add(LUNA, answer("REQ-01", hours=24), reasoning_effort="none")
    lines = compare(client, monkeypatch, capsys)
    assert "Modelo gpt-6-luna gpt-6-luna" in lines
    assert "Cuánto razona (reasoning) none low" in lines
    assert "accuracy 0,00 (0 de 1) 1,00 (1 de 1)" in lines


def test_an_experiment_whose_examples_were_deleted_is_left_out() -> None:
    client = FakeExperiments()
    client.add(LUNA, answer("REQ-01"))
    client.add(LUNA, ("deleted", answer("REQ-01")[1]))
    [experiment] = pick_latest(asyncio.run(load_experiments(cast(Client, client))))
    assert len(experiment.answers) == 1


def test_the_table_has_a_column_for_each_model(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    client = FakeExperiments()
    client.add(
        LUNA,
        answer("REQ-01", decision="request_order", hours=24, seconds=15.1, cost=0.002),
        answer("REQ-02", seconds=15),
    )
    client.add(
        EMBER,
        answer("REQ-01"),
        answer("REQ-02", decision="keep_investigating", hours=0),
    )
    client.add(HAIKU, answer("REQ-01"), ("REQ-02", None))
    lines = compare(client, monkeypatch, capsys)
    assert "Modelo gpt-6-luna muse-ember claude-haiku-5.5" in lines
    assert "precision 0,50 (1 de 2) - (0 de 0) - (0 de 0)" in lines
    assert "accuracy 0,50 (1 de 2) 0,50 (1 de 2) 1,00 (1 de 1)" in lines
    assert "recall 1,00 (1 de 1) 0,00 (0 de 1) - (0 de 0)" in lines
    assert "Se pasa (overreach) 1 0 0" in lines
    assert "Se queda corta (shortfall) 0 1 0" in lines
    # A request without an answer does not arrive in time.
    assert "En 15 s o menos 1 de 2 2 de 2 1 de 2" in lines
    assert "Sin respuesta 0 0 1" in lines
    assert "Coste (llm_cost) 0,0030 $ 0,0020 $ 0,0010 $" in lines
    assert "El coste no cuenta las peticiones sin respuesta: no se sabe cuánto gastaron." in lines


def test_shows_each_round_of_each_request(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    client = FakeExperiments()
    client.add(LUNA, answer("REQ-01"), answer("REQ-01", decision="drop_order"), ("REQ-01", None))
    client.add(EMBER, answer("REQ-01"), answer("REQ-01"), answer("REQ-01"))
    lines = compare(client, monkeypatch, capsys)
    assert "REQ-01 ✅❌➖ ✅✅✅" in lines


def test_warns_when_the_models_did_not_answer_the_same_number_of_requests(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    client = FakeExperiments()
    client.add(LUNA, answer("REQ-01"))
    client.add(EMBER, answer("REQ-01"), answer("REQ-01"))
    lines = compare(client, monkeypatch, capsys)
    assert "Peticiones 1 2" in lines
    assert any("no se pueden comparar" in line for line in lines)


def test_without_evaluations_it_says_what_to_do_first(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit):
        compare(FakeExperiments(), monkeypatch, capsys)
    assert "Lanza antes evaluate-model" in capsys.readouterr().err
