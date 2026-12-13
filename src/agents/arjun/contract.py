"""Arjun's shapes: what the model writes, what a delegation records, what comes back."""

from pydantic import BaseModel, Field

from agents.contract import Finding, SpecialistResult
from agents.sanjaya.contract import ExecutedQuery


class ModelFinding(BaseModel):
    """What the model writes. Citations are refs such as D1/Q2: delegation 1, its query Q2."""

    statement: str
    citations: list[str] = Field(default_factory=list)
    confidence: str = "low"


class ModelAnswer(BaseModel):
    problem_found: bool
    summary: str
    findings: list[ModelFinding] = Field(default_factory=list)
    specialists_disagree: bool = False
    gaps: list[str] = Field(default_factory=list)  # what could not be checked


class Delegation(BaseModel):
    id: str
    specialist: str
    question: str
    ok: bool
    error: str = ""
    seconds: float = 0.0
    result: SpecialistResult | None = None


class ArjunResult(BaseModel):
    trace_id: str
    problem_found: bool
    summary: str
    findings: list[Finding] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)
    delegations: list[Delegation] = Field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0
    seconds: float = 0.0
    stopped_reason: str = ""  # "", "token_limit" or "time_limit"

    @property
    def queries(self) -> list[ExecutedQuery]:
        """Every query any specialist ran, with ids like D1/Q2 so they match the citations."""
        out = []
        for d in self.delegations:
            for q in getattr(d.result, "queries", []) or []:
                out.append(q.model_copy(update={"id": f"{d.id}/{q.id}"}))
        return out
