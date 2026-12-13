"""What is stored and returned: the answer and what backs it, without the raw log rows."""

from agents.arjun.contract import ArjunResult

HIDDEN = {"owner", "ttl", "type", "investigationId"}


def result_view(result: ArjunResult) -> dict:
    return {
        "trace_id": result.trace_id,
        "problem_found": result.problem_found,
        "summary": result.summary,
        "findings": [f.model_dump() for f in result.findings],
        "gaps": result.gaps,
        "stopped_reason": result.stopped_reason,
        "seconds": result.seconds,
        "input_tokens": result.input_tokens,
        "output_tokens": result.output_tokens,
        "delegations": [
            {
                "id": d.id,
                "specialist": d.specialist,
                "ok": d.ok,
                "error": d.error,
                "seconds": d.seconds,
            }
            for d in result.delegations
        ],
        "queries": [
            {"id": q.id, "query": q.query, "ok": q.ok, "rows": q.row_count, "error": q.error}
            for q in result.queries
        ],
    }


def public(doc: dict) -> dict:
    """Strip internal fields (owner, ttl, partition key, Cosmos bookkeeping) before sending."""
    return {k: v for k, v in doc.items() if k not in HIDDEN and not k.startswith("_")}
