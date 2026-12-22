"""Unit tests for the anti-hallucination rescue-plan grounding validator."""

from agents.grounding import validate_recommendations_grounded


def test_grounding_passes_for_verified_references() -> None:
    result = validate_recommendations_grounded(
        recommendations=[
            {"source_refs": {"warehouse_id": "wh-1"}},
            {"source_refs": {"buyer_ids": ["b-1", "b-2"]}},
            {"source_refs": {"route_id": "route-bypass"}},
        ],
        narrative="Relative quality risk only. Human approval required.",
        warehouse_options=[{"warehouse_id": "wh-1"}],
        buyer_match={"allocations": [{"buyer_id": "b-1"}, {"buyer_id": "b-2"}]},
        route_options=[{"route_id": "route-bypass"}],
    )
    assert result["passed"] is True
    assert result["errors"] == []


def test_grounding_catches_fabricated_ids_and_safety_claims() -> None:
    result = validate_recommendations_grounded(
        recommendations=[
            {"source_refs": {"warehouse_id": "wh-FAKE"}},
            {"source_refs": {"buyer_ids": ["b-FAKE"]}},
            {"source_refs": {"route_id": "route-FAKE"}},
        ],
        narrative="This produce is guaranteed safe to eat.",
        warehouse_options=[{"warehouse_id": "wh-real"}],
        buyer_match={"allocations": [{"buyer_id": "b-real"}]},
        route_options=[{"route_id": "route-bypass"}],
    )
    assert result["passed"] is False
    assert len(result["errors"]) == 4
