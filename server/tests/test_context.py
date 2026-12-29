import sys

import pytest

from detective_on_trial.agent.context import build_context
from detective_on_trial.case.case_reader import DATA, load_requests, load_situation
from detective_on_trial.terminal import show_request


def test_contains_everything_known_at_that_moment() -> None:
    situation = load_situation(load_requests()[0])
    context = build_context(situation)
    assert (DATA / "regulations.md").read_text(encoding="utf-8").strip() in context
    assert situation.summary in context
    assert situation.request.story in context
    assert all(suspect.name in context for suspect in situation.suspects)
    assert all(item.content in context for item in situation.evidence)


def test_writes_dates_with_the_day_of_the_week() -> None:
    context = build_context(load_situation(load_requests()[0]))
    assert "Ahora es: martes 3 de noviembre de 2026, 12:00" in context


def test_the_terminal_shows_exactly_what_the_agent_receives(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "argv", ["show-request", "9"])
    show_request()
    assert capsys.readouterr().out == build_context(load_situation(load_requests()[8])) + "\n"


def test_rejects_a_request_that_does_not_exist(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["show-request", "13"])
    with pytest.raises(SystemExit):
        show_request()
