"""Tests for the compiled LangGraph rescue workflow and HITL interrupt/resume."""

from agents.graph import build_rescue_graph


def _high_risk_state() -> dict:
    return {
        "rescue_case_id": "rc-1",
        "organization_id": "org-1",
        "shipment_id": "shp-1",
        "shipment_code": "SHP-1042",
        "product_name": "Tomato",
        "quantity_kg": 5000.0,
        "origin_lat": 25.6892,
        "origin_lng": 85.1489,
        "dest_lat": 25.5941,
        "dest_lng": 85.1376,
        "current_lat": 25.6355,
        "current_lng": 85.2055,
        "temp_mean_c": 19.5,
        "temp_max_c": 22.0,
        "humidity_mean_pct": 70.0,
        "travel_hours": 8.0,
        "delay_hours": 9.5,
        "harvest_age_hours": 18.0,
        "reefer_fault": True,
        "initial_grade": "A",
        "risk_threshold": 50.0,
        "warehouse_options": [
            {
                "warehouse_id": "wh-patna-1",
                "name": "Patna Cool Hub A",
                "distance_km": 4.2,
                "available_capacity_kg": 6000.0,
                "estimated_storage_cost_inr": 4200.0,
                "data_source": "synthetic_demo",
            }
        ],
        "buyer_match": {
            "total_matched_kg": 1000.0,
            "allocations": [{"buyer_id": "b-1"}, {"buyer_id": "b-2"}],
        },
        "trace": [],
    }


def test_low_risk_short_circuits_without_rescue() -> None:
    graph = build_rescue_graph()
    state = {
        **_high_risk_state(),
        "temp_mean_c": 11.2,
        "temp_max_c": 11.8,
        "humidity_mean_pct": 90.0,
        "delay_hours": 0.0,
        "travel_hours": 3.0,
        "harvest_age_hours": 6.0,
        "reefer_fault": False,
    }
    config = {"configurable": {"thread_id": "low-risk-1"}}
    out = graph.invoke(state, config=config)
    snap = graph.get_state(config)
    assert snap.next == ()
    assert out["spoilage_risk"]["risk_score"] < 50.0
    assert out.get("ranked_recommendations") is None


def test_high_risk_pauses_then_executes_when_approved() -> None:
    graph = build_rescue_graph()
    config = {"configurable": {"thread_id": "high-approve-1"}}
    paused_state = graph.invoke(_high_risk_state(), config=config)
    snap = graph.get_state(config)
    assert "human_approval" in snap.next
    assert paused_state["grounding_check"]["passed"] is True
    assert len(paused_state["ranked_recommendations"]) == 3

    graph.update_state(
        config,
        {
            "approval_decision": "approved",
            "selected_option_rank": 1,
            "approved_by_user_id": "admin-1",
            "verification_passed": True,
        },
    )
    final_state = graph.invoke(None, config=config)
    assert final_state["execution_status"] == "executed:cold_storage_redirect"
    assert final_state["case_outcome"] == "closed"


def test_high_risk_escalates_when_rejected_or_verification_fails() -> None:
    graph = build_rescue_graph()
    rej_cfg = {"configurable": {"thread_id": "high-reject-1"}}
    graph.invoke(_high_risk_state(), config=rej_cfg)
    graph.update_state(rej_cfg, {"approval_decision": "rejected"})
    rej_out = graph.invoke(None, config=rej_cfg)
    assert rej_out["execution_status"] == "not_executed_escalated"
    assert rej_out["case_outcome"] == "escalated"

    fail_cfg = {"configurable": {"thread_id": "high-verify-fail-1"}}
    graph.invoke(_high_risk_state(), config=fail_cfg)
    graph.update_state(
        fail_cfg,
        {"approval_decision": "approved", "verification_passed": False},
    )
    fail_out = graph.invoke(None, config=fail_cfg)
    assert fail_out["case_outcome"] == "escalated"
