"""The one contract every specialist follows (architecture AD-3).

A specialist takes a Task and returns findings. Each finding has a statement, citations and a
confidence. The same shapes are used in-process now and over A2A later, so Arjun does not change
when a new specialist is added.
"""

from typing import Literal

from pydantic import BaseModel, Field

Confidence = Literal["high", "medium", "low", "unverified"]


class Task(BaseModel):
    question: str
    start: str
    end: str
    trace_id: str


class Citation(BaseModel):
    """Evidence for a finding. A KQL citation holds the exact query, window and row count."""

    id: str
    source: str = ""  # which specialist produced it
    type: Literal["kql", "doc"] = "kql"
    query: str = ""
    start: str = ""
    end: str = ""
    row_count: int = 0
    truncated: bool = False
    url: str = ""  # for a document citation, a link to the source file


class Finding(BaseModel):
    statement: str
    citations: list[Citation] = Field(default_factory=list)
    confidence: Confidence


class SpecialistResult(BaseModel):
    """What a specialist hands back to Arjun."""

    specialist: str = ""
    trace_id: str
    problem_found: bool
    summary: str
    findings: list[Finding] = Field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0
    error: str = ""  # set when the specialist could not do its job
