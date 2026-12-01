"""Independent offline teaching examples. No AI, network, writes or real accounts."""
from __future__ import annotations

import json
from collections.abc import Mapping

class InputError(ValueError):
    """Invalid or ambiguous input; caller must resolve it explicitly."""

def required_text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 500:
        raise InputError(f"invalid_{field}")
    return value.strip()

def task_contract(goal: object, deliverable: object, verification: object) -> dict:
    """Level 1: a structured, reviewable task specification, not an AI prompt engine."""
    return {
        "goal": required_text(goal, "goal"),
        "deliverable": required_text(deliverable, "deliverable"),
        "verification": required_text(verification, "verification"),
        "status": "DRAFT",
    }

def review_claims(rows: object, known_sources: object) -> dict:
    """Level 2: check source identifiers, not factual truth or semantic entailment."""
    if not isinstance(rows, list) or not 1 <= len(rows) <= 20:
        raise InputError("invalid_claims")
    if not isinstance(known_sources, (set, frozenset)) or not all(isinstance(s, str) and s.strip() for s in known_sources):
        raise InputError("invalid_source_registry")
    results = []
    for row in rows:
        if not isinstance(row, Mapping) or set(row) != {"claim", "source_id"}:
            raise InputError("invalid_claim")
        claim = required_text(row["claim"], "claim")
        sid = row["source_id"]
        if sid is not None:
            sid = required_text(sid, "source_id")
        results.append({"claim": claim, "source_id": sid,
                        "status": "SOURCE_REFERENCE_FOUND" if sid in known_sources else "REVIEW_REQUIRED"})
    return {"results": results, "fact_checked": False}

def route_request(record: object) -> dict:
    """Level 3: deterministic safety gate for a fictional classification result."""
    if not isinstance(record, Mapping) or set(record) != {"request_id", "category", "requires_human"}:
        raise InputError("invalid_request")
    rid = required_text(record["request_id"], "request_id")
    category = required_text(record["category"], "category").upper()
    human = record["requires_human"]
    if type(human) is not bool:
        raise InputError("invalid_requires_human")
    review = human or category not in {"PRODUCT", "GENERAL"}
    return {"request_id": rid, "category": category,
            "route": "HUMAN_REVIEW" if review else "DRAFT_ONLY",
            "send_authorized": False, "write_enabled": False}

# New invented public demo records, not copied from the course or any company.
CATALOG = (("EX-01", "Notebook", 0), ("EX-02", "Desk Lamp", 12), ("EX-03", "Pen", 5))

def lookup_inventory(query: object) -> dict:
    """Exact code/name lookup; distinguish missing records from zero stock."""
    key = required_text(query, "query").casefold()
    matches = [r for r in CATALOG if key in (r[0].casefold(), r[1].casefold())]
    if len(matches) > 1:
        return {"status": "AMBIGUOUS", "product": None, "write_enabled": False}
    if not matches:
        return {"status": "NOT_FOUND", "product": None, "write_enabled": False}
    code, name, quantity = matches[0]
    return {"status": "FOUND", "product": {"code": code, "name": name, "quantity": quantity}, "write_enabled": False}

def demo() -> dict:
    return {
        "task": task_contract("Compare two fictional plans", "Comparison table", "Verify each stated assumption"),
        "evidence": review_claims([{"claim": "Sample statement", "source_id": "S-01"}, {"claim": "Unlinked statement", "source_id": None}], {"S-01"}),
        "routing": route_request({"request_id": "EX-R01", "category": "FINANCE", "requires_human": False}),
        "inventory": [lookup_inventory("Notebook"), lookup_inventory("Unknown item")],
    }

if __name__ == "__main__":
    print(json.dumps(demo(), indent=2, ensure_ascii=False))
