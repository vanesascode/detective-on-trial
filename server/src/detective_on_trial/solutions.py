from pydantic import BaseModel, TypeAdapter

from detective_on_trial.case_reader import CASE


class Solution(BaseModel):
    request_id: str
    decision: str
    reason: str
    missing: str | None
    tests: str


def load_solutions() -> list[Solution]:
    return TypeAdapter(list[Solution]).validate_json((CASE / "expected.json").read_bytes())
