"""Anti-hallucination validator checking rescue plans against grounded tool JSON."""

from typing import Any

_FORBIDDEN_SAFETY_CLAIMS = (
    "guaranteed safe to eat",
    "100% safe for consumption",
    "microbiologically safe",
    "certified safe by ai",
)


def validate_recommendations_grounded(
    *,
    recommendations: list[dict[str, Any]],
    narrative: str,
    warehouse_options: list[dict[str, Any]],
    buyer_match: dict[str, Any],
    route_options: list[dict[str, Any]],
) -> dict[str, Any]:
    """Verify every referenced entity ID exists in deterministic upstream results."""
    valid_wh_ids = {str(w["warehouse_id"]) for w in warehouse_options if w.get("warehouse_id")}
    valid_route_ids = {str(r["route_id"]) for r in route_options if r.get("route_id")}
    valid_buyer_ids = {
        str(a["buyer_id"]) for a in buyer_match.get("allocations", []) if a.get("buyer_id")
    }

    errors: list[str] = []
    for rec in recommendations:
        refs = rec.get("source_refs") or {}
        if "warehouse_id" in refs and str(refs["warehouse_id"]) not in valid_wh_ids:
            errors.append(f"Unverified warehouse_id referenced: {refs['warehouse_id']}")
        if "route_id" in refs and str(refs["route_id"]) not in valid_route_ids:
            errors.append(f"Unverified route_id referenced: {refs['route_id']}")
        for bid in refs.get("buyer_ids", []):
            if str(bid) not in valid_buyer_ids:
                errors.append(f"Unverified buyer_id referenced: {bid}")

    lower_text = narrative.lower()
    for phrase in _FORBIDDEN_SAFETY_CLAIMS:
        if phrase in lower_text:
            errors.append(f"Forbidden food-safety guarantee phrasing detected: '{phrase}'")

    return {
        "passed": len(errors) == 0,
        "checked_recommendations": len(recommendations),
        "errors": errors,
    }
