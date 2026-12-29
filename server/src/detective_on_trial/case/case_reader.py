from pathlib import Path
from typing import Literal

from pydantic import AwareDatetime, BaseModel, TypeAdapter

DATA = Path(__file__).parents[4] / "data"
CASE = DATA / "cases" / "last_chime"

OrderType = Literal["search", "read_documents", "detention"]


class Request(BaseModel):
    request_id: str
    requested_at: AwareDatetime
    planned_for: AwareDatetime
    order_type: OrderType
    target: str
    story: str


class Suspect(BaseModel):
    name: str
    age: int
    relation: str


class Evidence(BaseModel):
    evidence_id: str
    available_at: AwareDatetime
    kind: Literal["object", "document", "statement", "report"]
    title: str
    content: str


class CaseFile(BaseModel):
    summary: str
    suspects: list[Suspect]
    evidence: list[Evidence]


class ArchiveEntry(BaseModel):
    topic: str
    fact: str


class Situation(BaseModel):
    """What is known at the moment of a request."""

    summary: str
    request: Request
    suspects: list[Suspect]
    evidence: list[Evidence]
    regulations: str


def load_requests() -> list[Request]:
    return TypeAdapter(list[Request]).validate_json((CASE / "requests.json").read_bytes())


def load_archive() -> list[str]:
    entries = TypeAdapter(list[ArchiveEntry]).validate_json((DATA / "archive.json").read_bytes())
    return [entry.fact for entry in entries]


def load_situation(request: Request) -> Situation:
    case_file = CaseFile.model_validate_json((CASE / "case_file.json").read_bytes())
    return Situation(
        summary=case_file.summary,
        request=request,
        suspects=case_file.suspects,
        evidence=[item for item in case_file.evidence if item.available_at <= request.requested_at],
        regulations=(DATA / "regulations.md").read_text(encoding="utf-8"),
    )
