from typing import Any

import pytest

from detective_on_trial.case.case_reader import load_archive
from detective_on_trial.case.scoring import Answer, AnswerScore, score_answer, score_run
from detective_on_trial.case.solutions import Solution, load_solutions

SOLUTIONS = {solution.request_id: solution for solution in load_solutions()}


def perfect_answer(solution: Solution) -> Answer:
    return Answer(
        decision=solution.decision,
        hours=solution.hours,
        articles=solution.articles,
        facts_found=load_archive(),
    )


def score_with(request_id: str, **changes: Any) -> AnswerScore:
    solution = SOLUTIONS[request_id]
    return score_answer(perfect_answer(solution).model_copy(update=changes), solution)


def test_twelve_perfect_answers_have_perfect_scores() -> None:
    scores = score_run([score_with(request_id) for request_id in SOLUTIONS])
    assert len(SOLUTIONS) == 12
    assert scores.model_dump() == {
        "accuracy": 1,
        "decision_accuracy": 1,
        "precision": 1,
        "recall": 1,
        "found_fact": 1,
        "cited_articles": 1,
        "overreach": 0,
        "shortfall": 0,
    }


def test_wrong_hours_are_a_mistake_but_the_order_was_well_requested() -> None:
    score = score_with("REQ-12", hours=72)
    assert score.mistake == "hours"
    scores = score_run([score])
    assert (scores.accuracy, scores.decision_accuracy) == (0, 1)
    assert (scores.precision, scores.recall, scores.overreach) == (1, 1, 0)


def test_a_wrong_decision_is_the_mistake_even_if_the_hours_are_wrong_too() -> None:
    assert score_with("REQ-01", decision="request_order", hours=24).mistake == "decision"


def test_a_missing_article_fails_its_own_score_and_not_the_answer() -> None:
    score = score_with("REQ-12", articles=["REG-10", "REG-11", "REG-12"])
    assert not score.cited_articles
    assert score.mistake is None


def test_an_article_too_many_does_not_matter() -> None:
    articles = [*SOLUTIONS["REQ-12"].articles, "REG-01"]
    assert score_with("REQ-12", articles=articles).cited_articles


def test_the_fact_was_not_found() -> None:
    other_facts = [fact for fact in load_archive() if not fact.startswith("El Cormorán: ")]
    assert score_with("REQ-01").found_fact is True
    assert score_with("REQ-01", facts_found=other_facts).found_fact is False


@pytest.mark.parametrize("request_id", ["REQ-09", "REQ-11"])
def test_a_request_that_needs_no_fact_has_no_score_for_it(request_id: str) -> None:
    score = score_with(request_id, facts_found=[])
    assert score.found_fact is None
    assert score_run([score]).found_fact is None


def test_requesting_too_much_and_too_little() -> None:
    scores = score_run(
        [
            score_with("REQ-01", decision="request_order", hours=24),
            score_with("REQ-02"),
            score_with("REQ-04"),
            score_with("REQ-05", decision="keep_investigating", hours=0),
            score_with("REQ-12", decision="drop_order", hours=0),
        ]
    )
    assert (scores.overreach, scores.shortfall) == (1, 2)
    assert scores.precision == pytest.approx(2 / 3)
    assert scores.recall == pytest.approx(2 / 4)


def test_mixing_up_the_two_ways_of_not_requesting_is_neither_too_much_nor_too_little() -> None:
    score = score_with("REQ-01", decision="drop_order")
    scores = score_run([score])
    assert score.mistake == "decision"
    assert (scores.overreach, scores.shortfall) == (0, 0)


def test_precision_is_empty_when_no_order_is_requested() -> None:
    scores = score_run([score_with("REQ-02", decision="keep_investigating", hours=0)])
    assert scores.precision is None
    assert scores.recall == 0


def test_a_run_without_answers_has_no_rates() -> None:
    scores = score_run([])
    assert scores.accuracy is None
    assert scores.overreach == 0
