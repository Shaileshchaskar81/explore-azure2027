"""The contract every specialist returns (architecture AD-3, AD-4)."""

from typing import Literal

from pydantic import BaseModel, Field

from agents.contract import SpecialistResult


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


class SanjayaResult(SpecialistResult):
    """The shared result plus the queries that ran, kept for checking and for the evals."""

    specialist: str = "sanjaya"
    queries: list[ExecutedQuery] = Field(default_factory=list)
