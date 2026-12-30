from pydantic import BaseModel, TypeAdapter

from detective_on_trial.case.case_reader import CASE
from detective_on_trial.case.hours_calculator import Step


class Solution(BaseModel):
    request_id: str
    decision: str
    hours: int
    articles: list[str]
    calculation: list[Step]
    reason: str
    missing: str | None
    needs: list[str]
    tests: str


def load_solutions() -> list[Solution]:
    return TypeAdapter(list[Solution]).validate_json((CASE / "expected.json").read_bytes())
