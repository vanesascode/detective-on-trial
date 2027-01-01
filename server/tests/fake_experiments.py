from collections import Counter
from collections.abc import AsyncGenerator, Sequence
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any

from detective_on_trial.case.solutions import Solution, load_solutions
from detective_on_trial.services.archive_search import EMBEDDING_MODEL
from detective_on_trial.services.model_client import MODELS

SOLUTIONS = {solution.request_id: solution for solution in load_solutions()}
# Of each model, one that is in the list.
EFFORTS = {entry["model"]: entry["effort"] for entry in reversed(MODELS)}


def saved_output(solution: Solution, **changes: Any) -> dict[str, Any]:
    """What LangSmith saves of a perfect answer, with some changes."""
    perfect: dict[str, Any] = {
        "decision": solution.decision,
        "hours": solution.hours,
        "articles": solution.articles,
        "facts_found": solution.needs,
        "reasoning": "",
        "message": "",
        "queries": [],
        "cost": 0.001,
        "seconds": 6,
    }
    return {**perfect, **changes}


class FakeExperiments:
    """The part of the LangSmith client that reads what is already there."""

    def __init__(self) -> None:
        self._projects: list[SimpleNamespace] = []
        self._runs: list[SimpleNamespace] = []
        self.runs = self

    def add(
        self,
        model: str,
        *answers: tuple[str, dict[str, Any] | None],
        reasoning_effort: str | None = None,
        embedding_model: str = EMBEDDING_MODEL,
    ) -> None:
        """Each experiment starts one hour after the one before.

        It was launched with as many rounds as times its most repeated request appears.
        """
        number = len(self._projects)
        project = SimpleNamespace(
            id=f"experiment-{number}",
            metadata={
                "model": model,
                "reasoning_effort": reasoning_effort or EFFORTS[model],
                "embedding_model": embedding_model,
                "num_repetitions": max(Counter(example_id for example_id, _ in answers).values()),
            },
            start_time=datetime(2026, 12, 30, tzinfo=UTC) + timedelta(hours=number),
        )
        # LangSmith gives the newest ones first.
        self._projects.insert(0, project)
        self._runs += [
            SimpleNamespace(project_id=project.id, reference_example_id=example_id, outputs=outputs)
            for example_id, outputs in answers
        ]

    def add_from_the_website(self) -> None:
        """LangSmith can also launch experiments, and they do not say which model was used."""
        self._projects.append(
            SimpleNamespace(
                id="website", metadata={}, start_time=datetime(2026, 12, 29, tzinfo=UTC)
            )
        )
        self._runs.append(
            SimpleNamespace(project_id="website", reference_example_id="REQ-01", outputs=None)
        )

    def has_dataset(self, *, dataset_name: str) -> bool:
        return True

    def read_dataset(self, *, dataset_name: str) -> SimpleNamespace:
        return SimpleNamespace(id="dataset")

    def list_projects(self, *, reference_dataset_id: str) -> list[SimpleNamespace]:
        return self._projects

    def list_examples(self, *, dataset_name: str) -> list[SimpleNamespace]:
        """Only the requests that some experiment uses, so that a test can have just a few."""
        used = {run.reference_example_id for run in self._runs}
        return [
            SimpleNamespace(id=request_id, outputs=solution.model_dump(mode="json"))
            for request_id, solution in SOLUTIONS.items()
            if request_id in used
        ]

    async def query(
        self, *, reference_dataset_id: str, is_root: bool, selects: Sequence[str]
    ) -> AsyncGenerator[SimpleNamespace]:
        """Only by dataset: by project, the real one leaves out what is older than a day."""
        for run in self._runs:
            yield run
