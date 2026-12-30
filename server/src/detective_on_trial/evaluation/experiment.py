"""Evaluates a model in LangSmith.

dataset -> target -> evaluator -> summary evaluator
"""

# LangSmith does not declare all of its types.
# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false

import time
from collections.abc import Callable, Coroutine, Sequence
from datetime import datetime
from decimal import Decimal
from statistics import median
from typing import Any, NamedTuple

from langsmith import Client, aevaluate
from langsmith.evaluation import EvaluationResult, EvaluationResults
from langsmith.schemas import Example, Run
from pydantic import BaseModel

from detective_on_trial.agent.graph import MAX_TOOL_USES, Model, start_conversation, work_on
from detective_on_trial.agent.tools import TOOLS, Search
from detective_on_trial.case.case_reader import Request, load_requests, load_situation
from detective_on_trial.case.scoring import Answer, AnswerScore, score_answer, score_run
from detective_on_trial.case.solutions import Solution, load_solutions
from detective_on_trial.services.archive_search import EMBEDDING_MODEL
from detective_on_trial.services.model_client import (
    MODELS,
    ModelClient,
    ModelError,
    Price,
    RecordCall,
)
from detective_on_trial.services.spending_tracker import SpendingTracker


class TokenUse(NamedTuple):
    read: int
    written: int


DATASET = "detective-on-trial-last-chime"
# Measured with the model that uses the most tokens, and rounded up (2026-12-30).
USUAL_REQUEST = TokenUse(read=23_000, written=1_500)
BIGGEST_CALL = TokenUse(read=10_500, written=1_100)
# What that same model counts in the text of `count_tokens`. If the text changes, measure it again.
REFERENCE_TOKENS = 5_293
# That model, and what each request really cost with it: the most expensive one so far.
REFERENCE_MODEL = "claude-haiku-5.5"
REFERENCE_COST_PER_REQUEST = Decimal("0.003")
# The announcement, one call for each use of a tool, and the decision. Without repeated calls.
MOST_CALLS = MAX_TOOL_USES + 2

Target = Callable[[dict[str, Any]], Coroutine[Any, Any, dict[str, Any]]]


class Output(Answer):
    """What LangSmith saves of the detective's work on one request."""

    reasoning: str
    message: str
    queries: list[str]
    cost: float
    seconds: float


class RequestAnswer(BaseModel):
    """What the detective did in one request. The output is None when the request failed."""

    output: Output | None
    solution: Solution
    # Why there is no output. It is only known when the experiment has just ended.
    failure: str | None = None


class ExperimentResult(BaseModel):
    """What is told of an experiment when it ends. The details are in LangSmith."""

    address: str | None
    answers: list[RequestAnswer]


class SavedExperiment(BaseModel):
    """An experiment read from LangSmith."""

    model: str
    reasoning_effort: str
    embedding_model: str
    started_at: datetime
    # It is false when it was cut, or when less than half was answered.
    is_valid: bool
    answers: list[RequestAnswer]


async def count_tokens(model: ModelClient) -> int:
    """How many tokens the model counts in how the detective starts the first request.

    Each model splits the same text in its own way. It is a real call, so it costs money.
    """
    messages = start_conversation(load_situation(load_requests()[0]))
    reply = await model.reply("count_tokens", messages, TOOLS)
    if not reply.usage_metadata:
        raise ModelError("OpenRouter no ha dicho cuántas fichas ha leído el modelo")
    return reply.usage_metadata["input_tokens"]


def estimate_cost(price: Price, tokens: int) -> tuple[Decimal, Decimal]:
    """What one request usually costs, and in the worst case, given what `count_tokens` says.

    The provider's cache may save some.
    """
    scale = Decimal(tokens) / REFERENCE_TOKENS
    return (
        scale * _calculate_cost(price, USUAL_REQUEST),
        scale * MOST_CALLS * _calculate_cost(price, BIGGEST_CALL),
    )


def _calculate_cost(price: Price, tokens: TokenUse) -> Decimal:
    return tokens.read * price.prompt + tokens.written * price.completion


def upload_dataset(client: Client) -> list[str]:
    """Leave in LangSmith the requests of the case, each one with its solution.

    It returns the ones that were there but have been corrected since.
    """
    if not client.has_dataset(dataset_name=DATASET):
        client.create_dataset(DATASET, description="Las 12 peticiones de «La última campanada»")
    uploaded = {
        (example.inputs or {})["request"]["request_id"]: example
        for example in client.list_examples(dataset_name=DATASET)
    }
    solutions = {solution.request_id: solution for solution in load_solutions()}
    wanted = {
        request.request_id: {
            # In one field, because the table of LangSmith only shows one: this way it has the id.
            "inputs": {"request": request.model_dump(mode="json")},
            "outputs": solutions[request.request_id].model_dump(mode="json"),
        }
        for request in load_requests()
    }
    missing = [example for request_id, example in wanted.items() if request_id not in uploaded]
    if missing:
        client.create_examples(dataset_name=DATASET, examples=missing)
    corrected = {
        request_id: {"id": old.id, **wanted[request_id]}
        for request_id, old in uploaded.items()
        if request_id in wanted
        and {"inputs": old.inputs, "outputs": old.outputs} != wanted[request_id]
    }
    if corrected:
        client.update_examples(dataset_name=DATASET, updates=list(corrected.values()))
    return list(corrected)


def create_target(
    create_model: Callable[[RecordCall], Model], search: Search, spending_tracker: SpendingTracker
) -> Target:
    """The target only receives the inputs of an example: the request, without its solution."""

    async def target(inputs: dict[str, Any]) -> dict[str, Any]:
        spending_tracker.check_limit()
        costs: list[Decimal] = []
        facts_by_query: dict[str, list[str]] = {}

        def record_call(step: str, model_name: str, cost: Decimal, seconds: float) -> None:
            costs.append(cost)
            spending_tracker.record_call(step, model_name, cost, seconds)

        async def noted_search(query: str) -> list[str]:
            facts_by_query[query] = await search(query)
            return facts_by_query[query]

        situation = load_situation(Request.model_validate(inputs["request"]))
        start = time.monotonic()
        decision = await work_on(
            situation, create_model(record_call), noted_search, lambda _step, _added: None
        )
        seconds = time.monotonic() - start
        return Output(
            **decision.model_dump(),
            facts_found=[fact for facts in facts_by_query.values() for fact in facts],
            queries=list(facts_by_query),
            cost=float(sum(costs)),
            seconds=seconds,
        ).model_dump()

    return target


async def run_experiment(
    client: Client, model_name: str, reasoning_effort: str, target: Target, repetitions: int
) -> ExperimentResult:
    """Run every request with the model."""
    results = await aevaluate(
        target,
        data=DATASET,
        evaluators=[evaluate_answer],
        summary_evaluators=[evaluate_run],
        experiment_prefix=f"{model_name.split('/')[-1]}-{reasoning_effort}",
        metadata={
            "model": model_name,
            "reasoning_effort": reasoning_effort,
            "embedding_model": EMBEDDING_MODEL,
        },
        num_repetitions=repetitions,
        # One at a time: several at once would make each other slower, and the time is a score.
        max_concurrency=1,
        client=client,
    )
    answers = [
        read_answer(row["run"].outputs, row["example"], row["run"].error) async for row in results
    ]
    return ExperimentResult(
        address=results.url,
        # LangSmith does not keep the order of the case.
        answers=sorted(answers, key=lambda answer: answer.solution.request_id),
    )


async def load_answers(client: Client) -> list[RequestAnswer]:
    return [
        answer for experiment in await load_experiments(client) for answer in experiment.answers
    ]


async def load_experiments(client: Client) -> list[SavedExperiment]:
    """Every experiment of evaluate-model that is in LangSmith, the oldest first.

    It calls no model.
    """
    if not client.has_dataset(dataset_name=DATASET):
        return []
    dataset = client.read_dataset(dataset_name=DATASET)
    # LangSmith keeps each experiment in a project of its own.
    projects = [
        project
        for project in client.list_projects(reference_dataset_id=dataset.id)
        # Those launched from the website do not say which model was used.
        if "embedding_model" in project.metadata
    ]
    if not projects:
        return []
    examples = {str(example.id): example for example in client.list_examples(dataset_name=DATASET)}
    # By dataset: by project, LangSmith leaves out what is older than a day.
    runs = client.runs.query(
        reference_dataset_id=str(dataset.id),
        is_root=True,
        selects=["OUTPUTS", "REFERENCE_EXAMPLE_ID", "PROJECT_ID"],
    )
    answers: dict[str, list[RequestAnswer]] = {str(project.id): [] for project in projects}
    async for run in runs:
        # An experiment outlives its examples when they are deleted.
        if run.project_id in answers and run.reference_example_id in examples:
            answer = read_answer(run.outputs, examples[run.reference_example_id])
            answers[run.project_id].append(answer)
    experiments = [
        SavedExperiment(
            model=project.metadata["model"],
            reasoning_effort=project.metadata["reasoning_effort"],
            embedding_model=project.metadata["embedding_model"],
            started_at=project.start_time,
            is_valid=_is_valid(
                answers[str(project.id)], len(examples) * project.metadata["num_repetitions"]
            ),
            answers=answers[str(project.id)],
        )
        for project in projects
    ]
    return sorted(experiments, key=lambda experiment: experiment.started_at)


def _is_valid(answers: list[RequestAnswer], expected: int) -> bool:
    answered = sum(answer.output is not None for answer in answers)
    return len(answers) == expected and answered * 2 >= expected


def pick_latest(experiments: Sequence[SavedExperiment]) -> list[SavedExperiment]:
    """The latest valid one of each model and reasoning effort, with the search used now."""
    latest = {
        (experiment.model, experiment.reasoning_effort): experiment
        for experiment in experiments
        if experiment.embedding_model == EMBEDDING_MODEL and experiment.is_valid
    }
    return [
        latest[entry["model"], entry["effort"]]
        for entry in MODELS
        if (entry["model"], entry["effort"]) in latest
    ]


def evaluate_answer(outputs: dict[str, Any], reference_outputs: dict[str, Any]) -> dict[str, Any]:
    if not _was_answered(outputs):
        return {"results": []}
    answer = Answer.model_validate(outputs)
    solution = Solution.model_validate(reference_outputs)
    score = score_answer(answer, solution)
    results: list[dict[str, Any]] = [
        {
            "key": "right_answer",
            "score": score.mistake is None,
            "comment": _explain_mistake(answer, solution, score),
        },
        {"key": "right_decision", "score": score.mistake != "decision"},
        {"key": "cited_articles", "score": score.cited_articles},
    ]
    if score.found_fact is not None:
        results.append({"key": "found_fact", "score": score.found_fact})
    return {"results": results}


def evaluate_run(runs: Sequence[Run], examples: Sequence[Example]) -> EvaluationResults:
    answers = [
        read_answer(run.outputs, example) for run, example in zip(runs, examples, strict=True)
    ]
    answered = [(answer.output, answer.solution) for answer in answers if answer.output]
    scores = score_run([score_answer(output, solution) for output, solution in answered])
    results = {
        **scores.model_dump(),
        "unanswered": len(runs) - len(answered),
        "llm_cost": sum(output.cost for output, _ in answered),
        "speed": median(output.seconds for output, _ in answered) if answered else None,
    }
    return EvaluationResults(
        results=[
            EvaluationResult(key=key, score=score)
            for key, score in results.items()
            if score is not None
        ]
    )


def read_answer(
    outputs: dict[str, Any] | None, example: Example, error: str | None = None
) -> RequestAnswer:
    return RequestAnswer(
        output=Output.model_validate(outputs) if _was_answered(outputs) else None,
        solution=Solution.model_validate(example.outputs),
        # The rest of the lines are the technical details.
        failure=error.splitlines()[0] if error else None,
    )


def _was_answered(outputs: dict[str, Any] | None) -> bool:
    """A request that failed counts as unanswered, and not as a mistake.

    LangSmith does not leave its outputs empty: it gives {"output": None}.
    """
    return outputs is not None and "decision" in outputs


def _explain_mistake(answer: Answer, solution: Solution, score: AnswerScore) -> str | None:
    match score.mistake:
        case "decision":
            return f"Falla la decisión: {answer.decision} en lugar de {solution.decision}"
        case "hours":
            return f"Fallan las horas: {answer.hours} en lugar de {solution.hours}"
        case None:
            return None
