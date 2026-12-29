import sys

import pytest

from detective_on_trial.case.hours_calculator import OrderHours, calculate_hours
from detective_on_trial.case.solutions import load_solutions
from detective_on_trial.terminal import show_hours


@pytest.mark.parametrize(
    ("request_id", "result"),
    [
        ("REQ-02", calculate_hours("search", someone_lives_there=False)),
        ("REQ-04", calculate_hours("read_documents")),
        ("REQ-05", calculate_hours("search", someone_lives_there=True)),
        ("REQ-11", calculate_hours("search", someone_lives_there=True)),
        ("REQ-12", calculate_hours("detention", banned_poison=True, full_hours_in_station=5)),
    ],
)
def test_gives_the_hours_and_the_steps_of_the_solution(request_id: str, result: OrderHours) -> None:
    solution = next(item for item in load_solutions() if item.request_id == request_id)
    assert result.hours == solution.hours
    assert result.calculation == solution.calculation


def test_a_detention_without_poison_or_previous_hours() -> None:
    result = calculate_hours("detention")
    assert result.hours == 48
    assert [step.step for step in result.calculation] == ["Detención"]


def test_a_vehicle_has_its_own_hours() -> None:
    result = calculate_hours("search", vehicle=True)
    assert result.hours == 12
    assert [step.step for step in result.calculation] == ["Vehículo"]


def test_a_minor_has_fewer_hours_and_the_poison_does_not_add_more() -> None:
    result = calculate_hours("detention", minor=True, banned_poison=True, full_hours_in_station=5)
    assert result.hours == 19
    assert [step.hours for step in result.calculation] == [24, -5]


def test_rejects_a_detention_with_no_hours_left() -> None:
    with pytest.raises(ValueError, match="todas las horas"):
        calculate_hours("detention", minor=True, full_hours_in_station=24)


def test_asks_whether_someone_lives_there() -> None:
    with pytest.raises(ValueError, match="si vive alguien"):
        calculate_hours("search")


def test_rejects_negative_hours_in_the_station() -> None:
    with pytest.raises(ValueError, match="no pueden ser negativas"):
        calculate_hours("detention", full_hours_in_station=-5)


def test_the_terminal_shows_the_steps_and_the_total(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    arguments = ["detention", "--banned-poison", "--hours-in-station", "5"]
    monkeypatch.setattr(sys, "argv", ["show-hours", *arguments])
    show_hours()
    lines = capsys.readouterr().out.splitlines()
    assert [line.split()[-1] for line in lines[:-1]] == ["48", "24", "-5"]
    assert lines[-1] == "Total: 67 horas"


def test_the_terminal_says_what_is_missing(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "argv", ["show-hours", "search"])
    with pytest.raises(SystemExit):
        show_hours()
    assert "si vive alguien" in capsys.readouterr().err
