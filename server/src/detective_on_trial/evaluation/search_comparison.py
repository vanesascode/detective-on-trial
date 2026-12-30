"""Compares embedding models with the searches that the detective has already made.

It repeats each search with each model, and does not call the detective: it is free.
"""

import time
from collections.abc import Sequence
from statistics import median

from pydantic import BaseModel

from detective_on_trial.evaluation.experiment import RequestAnswer
from detective_on_trial.services.archive_search import (
    EVALUATION_DATABASE,
    find_facts,
    open_archive,
)

EMBEDDING_MODELS = (
    "sentence-transformers/all-MiniLM-L6-v2",
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    "jinaai/jina-embeddings-v2-base-es",
)


class SearchCase(BaseModel):
    """A fact that a request needs, and what the detective searched for in that request."""

    request_id: str
    # The beginning of a fact of the archive.
    need: str
    queries: list[str]


class SearchScores(BaseModel):
    embedding_model: str
    # The best place of each fact among the results, or None when no search found it.
    places: list[int | None]
    # Of one search. None when there was none.
    seconds: float | None


def list_cases(answers: Sequence[RequestAnswer]) -> list[SearchCase]:
    return [
        SearchCase(request_id=answer.solution.request_id, need=need, queries=answer.output.queries)
        for answer in answers
        if answer.output
        for need in answer.solution.needs
    ]


async def try_model(embedding_model: str, cases: Sequence[SearchCase]) -> SearchScores:
    places: list[int | None] = []
    seconds: list[float] = []
    async with open_archive(EVALUATION_DATABASE, embedding_model) as session:
        for case in cases:
            found: list[int] = []
            for query in case.queries:
                start = time.monotonic()
                facts = await find_facts(session, query)
                seconds.append(time.monotonic() - start)
                found += [
                    place for place, fact in enumerate(facts, 1) if fact.startswith(case.need)
                ]
            places.append(min(found, default=None))
    return SearchScores(
        embedding_model=embedding_model,
        places=places,
        seconds=median(seconds) if seconds else None,
    )
