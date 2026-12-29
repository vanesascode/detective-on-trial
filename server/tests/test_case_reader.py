import pytest

from detective_on_trial.case.case_reader import load_requests, load_situation


def evidence_ids(number: int) -> list[str]:
    situation = load_situation(load_requests()[number - 1])
    return [item.evidence_id for item in situation.evidence]


def test_reads_the_twelve_requests_in_order() -> None:
    assert [request.request_id for request in load_requests()] == [
        f"REQ-{number:02}" for number in range(1, 13)
    ]


@pytest.mark.parametrize(("number", "expected"), [(1, 5), (5, 10), (9, 18), (12, 25)])
def test_only_the_evidence_that_already_existed(number: int, expected: int) -> None:
    assert evidence_ids(number) == [f"EV-{position:02}" for position in range(1, expected + 1)]


def test_counts_when_it_is_requested_and_not_when_it_is_planned() -> None:
    request = load_requests()[8]
    baker = load_situation(load_requests()[11]).evidence[18]
    assert request.requested_at < baker.available_at <= request.planned_for
    assert baker.evidence_id not in evidence_ids(9)
