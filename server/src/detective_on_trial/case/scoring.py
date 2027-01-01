from collections.abc import Sequence
from typing import Literal

from pydantic import BaseModel

from detective_on_trial.case.solutions import Solution


class Answer(BaseModel):
    """What is scored of the detective's work on one request."""

    decision: str
    hours: int
    articles: list[str]
    facts_found: list[str]


class AnswerScore(BaseModel):
    # The hours only count when the decision is right.
    mistake: Literal["decision", "hours"] | None
    order_requested: bool
    order_expected: bool
    cited_articles: bool
    # None when the request needs no fact of the archive.
    found_fact: bool | None


class RunScores(BaseModel):
    """The scores of many answers. A rate is None when there is nothing to divide by."""

    accuracy: float | None
    decision_accuracy: float | None
    precision: float | None
    recall: float | None
    found_fact: float | None
    cited_articles: float | None
    overreach: int
    shortfall: int


def score_answer(answer: Answer, solution: Solution) -> AnswerScore:
    if answer.decision != solution.decision:
        mistake = "decision"
    elif answer.hours != solution.hours:
        mistake = "hours"
    else:
        mistake = None
    return AnswerScore(
        mistake=mistake,
        order_requested=answer.decision == "request_order",
        order_expected=solution.decision == "request_order",
        cited_articles=set(solution.articles) <= set(answer.articles),
        found_fact=_found_every_fact(answer.facts_found, solution.needs),
    )


def list_hits(scores: Sequence[AnswerScore]) -> dict[str, list[bool]]:
    """For each rate, the answers that it looks at and whether each one is a hit."""
    return {
        "accuracy": [score.mistake is None for score in scores],
        "decision_accuracy": [score.mistake != "decision" for score in scores],
        "precision": [score.order_expected for score in scores if score.order_requested],
        "recall": [score.order_requested for score in scores if score.order_expected],
        "found_fact": [score.found_fact for score in scores if score.found_fact is not None],
        "cited_articles": [score.cited_articles for score in scores],
    }


def score_run(scores: Sequence[AnswerScore]) -> RunScores:
    return RunScores(
        **{name: _rate(hits) for name, hits in list_hits(scores).items()},
        overreach=sum(score.order_requested and not score.order_expected for score in scores),
        shortfall=sum(score.order_expected and not score.order_requested for score in scores),
    )


def _found_every_fact(facts_found: list[str], needs: list[str]) -> bool | None:
    """Each need is the beginning of a fact of the archive."""
    if not needs:
        return None
    return all(any(fact.startswith(need) for fact in facts_found) for need in needs)


def _rate(results: list[bool]) -> float | None:
    return sum(results) / len(results) if results else None
