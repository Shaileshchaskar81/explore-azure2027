"""Check Arjun's answer: every citation must come from something a specialist returned (AD-4)."""

from agents.arjun.contract import Delegation, ModelAnswer
from agents.contract import Citation, Finding


def available_citations(delegations: list[Delegation]) -> dict[str, Citation]:
    """Every ref Arjun may cite, like D1/Q2, mapped to the evidence behind it."""
    refs: dict[str, Citation] = {}
    for d in delegations:
        if d.result is None:
            continue
        for finding in d.result.findings:
            for c in finding.citations:
                ref = f"{d.id}/{c.id}"
                refs[ref] = c.model_copy(update={"id": ref, "source": d.specialist})
        # Queries that ran but no finding cited are still real evidence the specialist returned.
        for q in getattr(d.result, "queries", []) or []:
            ref = f"{d.id}/{q.id}"
            if q.ok and ref not in refs:
                refs[ref] = Citation(
                    id=ref,
                    source=d.specialist,
                    query=q.query,
                    start=q.start,
                    end=q.end,
                    row_count=q.row_count,
                    truncated=q.truncated,
                )
    return refs


def to_findings(answer: ModelAnswer, delegations: list[Delegation]) -> list[Finding]:
    """A finding keeps only real citations. With none it is "unverified"; if the specialists
    disagree, no finding is more than "low"."""
    refs = available_citations(delegations)
    findings = []
    for item in answer.findings:
        citations = [refs[r] for r in dict.fromkeys(item.citations) if r in refs]
        confidence = item.confidence if item.confidence in ("high", "medium", "low") else "low"
        if not citations:
            confidence = "unverified"
        elif answer.specialists_disagree:
            confidence = "low"
        findings.append(
            Finding(statement=item.statement, citations=citations, confidence=confidence)
        )
    return findings


def passthrough_findings(delegations: list[Delegation]) -> list[Finding]:
    """Used when Arjun could not finish: the specialists' own checked findings, with new refs."""
    out = []
    for d in delegations:
        if d.result is None:
            continue
        for finding in d.result.findings:
            citations = [
                c.model_copy(update={"id": f"{d.id}/{c.id}", "source": d.specialist})
                for c in finding.citations
            ]
            out.append(finding.model_copy(update={"citations": citations}))
    return out
