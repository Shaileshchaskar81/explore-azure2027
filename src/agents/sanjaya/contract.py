"""The contract every specialist returns (architecture AD-3, AD-4)."""

from typing import Literal

from pydantic import BaseModel, Field

Confidence = Literal["high", "medium", "low", "unverified"]


class Citation(BaseModel):
    """Evidence for a finding: a query that really ran in this investigation."""

    id: str
    type: Literal["kql"] = "kql"
    query: str
    start: str
    end: str
    row_count: int
    truncated: bool


class ModelFinding(BaseModel):
    """What the model writes. Citations are only ids such as Q1."""

    statement: str
    citations: list[str] = Field(default_factory=list)
    confidence: Literal["high", "medium", "low"] = "low"


class ModelAnswer(BaseModel):
    """The model's structured answer."""

    problem_found: bool
    summary: str
    findings: list[ModelFinding] = Field(default_factory=list)


class Finding(BaseModel):
    statement: str
    citations: list[Citation]
    confidence: Confidence


class Task(BaseModel):
    question: str
    start: str
    end: str
    trace_id: str


class ExecutedQuery(BaseModel):
    """A query the tool was asked to run, whether or not it was allowed."""

    id: str
    query: str
    start: str
    end: str
    ok: bool
    row_count: int = 0
    truncated: bool = False
    error: str = ""
    columns: list[str] = Field(default_factory=list)
    rows: list[list] = Field(default_factory=list)


class SanjayaResult(BaseModel):
    trace_id: str
    problem_found: bool
    summary: str
    findings: list[Finding]
    queries: list[ExecutedQuery]
    input_tokens: int = 0
    output_tokens: int = 0
