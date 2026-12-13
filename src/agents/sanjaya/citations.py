"""Check that every finding cites only queries that really ran (AD-4)."""

from agents.contract import Citation, Finding
from agents.sanjaya.contract import ExecutedQuery, ModelAnswer


def to_findings(answer: ModelAnswer, executed: list[ExecutedQuery]) -> list[Finding]:
    """Turn the model's findings into checked findings.

    A citation counts only if it names a query that ran and was allowed. A finding with no
    valid citation is kept but labelled "unverified", so nobody mistakes it for evidence.
    """
    by_id = {query.id: query for query in executed if query.ok}
    findings = []
    for item in answer.findings:
        citations = [
            Citation(
                id=query.id,
                source="sanjaya",
                query=query.query,
                start=query.start,
                end=query.end,
                row_count=query.row_count,
                truncated=query.truncated,
            )
            for query in (by_id.get(cid) for cid in dict.fromkeys(item.citations))
            if query is not None
        ]
        findings.append(
            Finding(
                statement=item.statement,
                citations=citations,
                confidence=item.confidence if citations else "unverified",
            )
        )
    return findings
