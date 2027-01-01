import sys
from typing import Any

import pytest

from detective_on_trial.case.scoring import list_hits
from detective_on_trial.case.solutions import load_solutions
from detective_on_trial.evaluation.experiment import ExperimentResult, Output, RequestAnswer
from detective_on_trial.evaluation.result_tables import show_report

SOLUTIONS = {solution.request_id: solution for solution in load_solutions()}


def answer_to(request_id: str, seconds: float = 6, **changes: Any) -> RequestAnswer:
    """The perfect answer, with some changes."""
    solution = SOLUTIONS[request_id]
    perfect: dict[str, Any] = {
        "decision": solution.decision,
        "hours": solution.hours,
        "articles": solution.articles,
        "facts_found": solution.needs,
    }
    work: dict[str, Any] = {
        "reasoning": "",
        "message": "",
        "queries": [],
        "cost": 0.001,
        "seconds": seconds,
    }
    output = Output.model_validate({**perfect, **work, **changes})
    return RequestAnswer(output=output, solution=solution)


def report_of(capsys: pytest.CaptureFixture[str], *answers: RequestAnswer) -> list[str]:
    show_report(ExperimentResult(address=None, answers=list(answers)))
    return [" ".join(line.split()) for line in capsys.readouterr().out.splitlines()]


def test_each_request_shows_the_answer_beside_the_solution(
    capsys: pytest.CaptureFixture[str],
) -> None:
    lines = report_of(
        capsys,
        answer_to("REQ-02"),
        answer_to("REQ-03"),
        answer_to("REQ-11", decision="keep_investigating", hours=0),
        answer_to("REQ-12", hours=72),
    )
    assert (
        "REQ-02 ✅ Pedir la orden, 48 horas Pedir la orden, 48 horas lo encontró (hacía falta)"
        in lines
    )
    assert "REQ-03 ✅ Está prohibido Está prohibido lo encontró (hacía falta)" in lines
    assert "REQ-11 ❌ Todavía no Pedir la orden, 24 horas no hacía falta" in lines
    assert (
        "REQ-12 ❌ Pedir la orden, 72 horas Pedir la orden, 67 horas lo encontró (hacía falta)"
        in lines
    )


def test_a_right_answer_also_says_what_was_missing(capsys: pytest.CaptureFixture[str]) -> None:
    lines = report_of(capsys, answer_to("REQ-01", facts_found=[], articles=["REG-01"]))
    assert "REQ-01 ✅ Todavía no Todavía no no lo encontró (hacía falta)" in lines
    assert "No citó REG-05" in lines


def test_the_scores_say_how_many_and_what_they_mean(capsys: pytest.CaptureFixture[str]) -> None:
    lines = report_of(
        capsys,
        answer_to("REQ-02", seconds=5),
        answer_to("REQ-11", seconds=9.4, decision="keep_investigating", hours=0),
        RequestAnswer(output=None, solution=SOLUTIONS["REQ-12"]),
    )
    assert "REQ-12 ⚠️ Sin respuesta Pedir la orden, 67 horas -" in lines
    assert "accuracy 0,50 1 de 2 acierta la decisión y también las horas" in lines
    assert "precision 1,00 1 de 1 de las órdenes que pidió, cuántas había que pedir" in lines
    assert "recall 0,50 1 de 2 de las órdenes que había que pedir, cuántas pidió" in lines
    assert "Tiempo por petición: 7,2 s (mediana). La más lenta, 9,4 s" in lines
    assert "1 de 3 sin respuesta: no cuentan en estas notas" in lines


def test_says_why_there_was_no_answer(capsys: pytest.CaptureFixture[str]) -> None:
    def failed(request_id: str, failure: str) -> RequestAnswer:
        return RequestAnswer(output=None, solution=SOLUTIONS[request_id], failure=failure)

    lines = report_of(
        capsys,
        failed("REQ-01", "Ha tardado demasiado"),
        failed("REQ-02", "Límite del mes"),
        failed("REQ-03", "Límite del mes"),
    )
    assert "1 vez: Ha tardado demasiado" in lines
    assert "2 veces: Límite del mes" in lines


def test_the_report_ends_with_a_guide_to_every_score(capsys: pytest.CaptureFixture[str]) -> None:
    lines = report_of(capsys, answer_to("REQ-01"))
    guide = lines[lines.index("Cómo se leen") :]
    for name in list_hits([]):
        assert any(line.startswith(name) for line in guide)


def test_when_every_request_fails_there_are_no_scores(capsys: pytest.CaptureFixture[str]) -> None:
    lines = report_of(capsys, RequestAnswer(output=None, solution=SOLUTIONS["REQ-01"]))
    assert "accuracy - 0 de 0 acierta la decisión y también las horas" in lines
    assert "1 de 1 sin respuesta: no cuentan en estas notas" in lines


@pytest.mark.parametrize("in_a_terminal", [True, False])
def test_only_a_terminal_gets_colors(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], in_a_terminal: bool
) -> None:
    monkeypatch.setattr(sys.stdout, "isatty", lambda: in_a_terminal)
    show_report(ExperimentResult(address=None, answers=[answer_to("REQ-01")]))
    assert ("\033[" in capsys.readouterr().out) == in_a_terminal
