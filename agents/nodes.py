"""Node implementations for the 6 core MVP SupplyShield AI LangGraph agents."""

import time
from typing import Any

from agents.grounding import validate_recommendations_grounded
from agents.llm_provider import NarrativeLLMProvider
from agents.state import ShipmentRescueState
from integrations.routing import RoutingAdapter
from integrations.weather import WeatherAdapter
from ml.predictor import predict_spoilage_risk
from ml.schema import GRADE_SCORES, resolve_product_profile


def _append_trace(
    state: ShipmentRescueState,
    *,
    agent_name: str,
    started: float,
    status: str = "completed",
    summary: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    history = list(state.get("trace") or [])
    history.append(
        {
            "agent_name": agent_name,
            "status": status,
            "latency_ms": max(0, int((time.perf_counter() - started) * 1000)),
            "summary": summary or {},
        }
    )
    return history


def monitor_node(state: ShipmentRescueState) -> dict[str, Any]:
    """Agent 1: Summarize shipment telemetry anomalies and cached weather context."""
    started = time.perf_counter()
    weather = state.get("weather_context") or WeatherAdapter(mode="fixture").get_current(
        float(state.get("current_lat", state.get("origin_lat", 25.6))),
        float(state.get("current_lng", state.get("origin_lng", 85.15))),
    )
    alerts: list[str] = []
    if state.get("reefer_fault"):
        alerts.append("reefer_fault")
    if float(state.get("delay_hours", 0.0)) >= 3.0:
        alerts.append("severe_eta_delay")
    if weather.get("heat_risk_flag"):
        alerts.append("ambient_heat_risk")

    return {
        "weather_context": weather,
        "monitoring_alerts": alerts,
        "trace": _append_trace(
            state,
            agent_name="shipment_iot_monitoring",
            started=started,
            summary={"alerts": alerts, "weather_source": weather.get("source")},
        ),
    }


def spoilage_risk_node(state: ShipmentRescueState) -> dict[str, Any]:
    """Agent 2: Invoke deterministic ML/heuristic spoilage risk scoring."""
    started = time.perf_counter()
    profile = resolve_product_profile(state.get("product_name", "Tomato"))
    temp_mean = float(state.get("temp_mean_c", profile.temp_min_c))
    temp_max = float(state.get("temp_max_c", temp_mean))
    travel_h = float(state.get("travel_hours", 0.0))
    delay_h = float(state.get("delay_hours", 0.0))
    hum_mean = float(state.get("humidity_mean_pct", 88.0))
    excess_c = max(0.0, temp_mean - profile.temp_max_c)
    hum_dev = max(0.0, profile.humidity_min_pct - hum_mean, hum_mean - profile.humidity_max_pct)

    features = {
        "product_code": float(profile.code),
        "temp_mean_c": temp_mean,
        "temp_max_c": max(temp_mean, temp_max),
        "temp_excess_deg_hrs": round(excess_c * (travel_h + delay_h * 0.7), 2),
        "humidity_mean_pct": hum_mean,
        "humidity_deviation_pct": round(hum_dev, 2),
        "travel_hours": travel_h,
        "delay_hours": delay_h,
        "harvest_age_hours": float(state.get("harvest_age_hours", 12.0)),
        "reefer_fault": 1.0 if state.get("reefer_fault") else 0.0,
        "initial_grade_score": GRADE_SCORES.get(str(state.get("initial_grade", "A")).upper(), 0.78),
    }
    risk = predict_spoilage_risk(features)
    return {
        "spoilage_risk": risk,
        "trace": _append_trace(
            state,
            agent_name="spoilage_prediction",
            started=started,
            summary={
                "risk_score": risk["risk_score"],
                "risk_level": risk["risk_level"],
                "model_version": risk["model_version"],
            },
        ),
    }


def warehouse_discovery_node(state: ShipmentRescueState) -> dict[str, Any]:
    """Agent 3: Pass through verified warehouse options gathered from DB/PostGIS."""
    started = time.perf_counter()
    warehouses = list(state.get("warehouse_options") or [])
    return {
        "warehouse_options": warehouses,
        "trace": _append_trace(
            state,
            agent_name="warehouse_discovery",
            started=started,
            summary={"candidate_count": len(warehouses)},
        ),
    }


def buyer_discovery_node(state: ShipmentRescueState) -> dict[str, Any]:
    """Agent 4: Pass through grounded split-buyer order matches."""
    started = time.perf_counter()
    buyer_match = dict(state.get("buyer_match") or {"total_matched_kg": 0.0, "allocations": []})
    return {
        "buyer_match": buyer_match,
        "trace": _append_trace(
            state,
            agent_name="buyer_discovery",
            started=started,
            summary={
                "matched_kg": buyer_match.get("total_matched_kg", 0.0),
                "allocation_count": len(buyer_match.get("allocations", [])),
            },
        ),
    }


def route_optimization_node(state: ShipmentRescueState) -> dict[str, Any]:
    """Agent 5: Compare original vs alternative bypass routes via RoutingAdapter."""
    started = time.perf_counter()
    existing = list(state.get("route_options") or [])
    if existing:
        routes = existing
    else:
        adapter = RoutingAdapter(mode="fixture")
        routes = adapter.compare_routes(
            origin_lat=float(state.get("current_lat", state.get("origin_lat", 25.68))),
            origin_lng=float(state.get("current_lng", state.get("origin_lng", 85.15))),
            dest_lat=float(state.get("dest_lat", 25.59)),
            dest_lng=float(state.get("dest_lng", 85.14)),
            congestion_delay_minutes=int(float(state.get("delay_hours", 0.0)) * 60),
        )
    return {
        "route_options": routes,
        "trace": _append_trace(
            state,
            agent_name="route_optimization",
            started=started,
            summary={"route_count": len(routes)},
        ),
    }


def rescue_planner_node(state: ShipmentRescueState) -> dict[str, Any]:
    """Agent 6: Build ranked grounded rescue options, draft narrative, and validate grounding."""
    started = time.perf_counter()
    warehouses = list(state.get("warehouse_options") or [])
    buyer_match = dict(state.get("buyer_match") or {"total_matched_kg": 0.0, "allocations": []})
    routes = list(state.get("route_options") or [])
    risk = state.get("spoilage_risk") or {"risk_score": 0.0, "risk_level": "low"}

    options: list[dict[str, Any]] = []

    if warehouses:
        best_wh = warehouses[0]
        options.append(
            {
                "option_type": "cold_storage_redirect",
                "title": f"Temporary Cold Storage: {best_wh['name']}",
                "summary": (
                    f"Redirect {state.get('quantity_kg', 0):.0f} kg to {best_wh['name']} "
                    f"({best_wh['distance_km']} km away, "
                    f"{best_wh['available_capacity_kg']:.0f} kg free)."
                ),
                "estimated_cost_inr": float(best_wh.get("estimated_storage_cost_inr", 0.0)),
                "relative_risk": "low",
                "source_refs": {
                    "warehouse_id": best_wh["warehouse_id"],
                    "data_source": best_wh.get("data_source", "synthetic_demo"),
                },
            }
        )

    allocations = buyer_match.get("allocations", [])
    if allocations:
        matched_kg = float(buyer_match.get("total_matched_kg", 0.0))
        buyer_ids = [a["buyer_id"] for a in allocations]
        options.append(
            {
                "option_type": "split_buyer_redistribution",
                "title": (
                    f"Split Buyer Redistribution ({len(allocations)} buyers, "
                    f"{matched_kg:.0f} kg)"
                ),
                "summary": (
                    f"Match {matched_kg:.0f} of {state.get('quantity_kg', 0):.0f} kg across "
                    f"{len(allocations)} recorded buyer orders. Requires partner confirmation."
                ),
                "estimated_cost_inr": round(len(allocations) * 650.0, 2),
                "relative_risk": "medium",
                "source_refs": {"buyer_ids": buyer_ids},
            }
        )

    bypass = next((r for r in routes if r.get("route_id") == "route-bypass"), None)
    if bypass is not None:
        options.append(
            {
                "option_type": "alternative_route",
                "title": f"{bypass['label']} (saves ~{bypass.get('time_saved_minutes', 0)} min)",
                "summary": (
                    f"Reroute {bypass['distance_km']} km bypassing congestion "
                    f"(est. fuel INR {bypass.get('estimated_fuel_cost_inr', 0):.0f})."
                ),
                "estimated_cost_inr": float(bypass.get("estimated_fuel_cost_inr", 0.0)),
                "relative_risk": "medium" if float(risk.get("risk_score", 0.0)) < 75 else "high",
                "source_refs": {"route_id": bypass["route_id"]},
            }
        )

    for idx, opt in enumerate(options, start=1):
        opt["rank"] = idx

    llm = NarrativeLLMProvider(provider=str(state.get("llm_provider", "mock")))
    facts = {
        "shipment_code": state.get("shipment_code"),
        "product_name": state.get("product_name"),
        "quantity_kg": state.get("quantity_kg"),
        "risk_score": risk.get("risk_score"),
        "risk_level": risk.get("risk_level"),
        "recommendations": options,
    }
    narrative, provider_used = llm.summarize(facts)
    grounding = validate_recommendations_grounded(
        recommendations=options,
        narrative=narrative,
        warehouse_options=warehouses,
        buyer_match=buyer_match,
        route_options=routes,
    )

    return {
        "ranked_recommendations": options,
        "narrative_summary": narrative,
        "llm_provider": provider_used,
        "grounding_check": grounding,
        "approval_decision": state.get("approval_decision", "pending"),
        "case_outcome": "awaiting_approval" if options and grounding["passed"] else "escalated",
        "trace": _append_trace(
            state,
            agent_name="rescue_planner",
            started=started,
            status="completed" if grounding["passed"] else "grounding_failed",
            summary={
                "option_count": len(options),
                "llm_provider": provider_used,
                "grounding_passed": grounding["passed"],
            },
        ),
    }


def human_approval_node(state: ShipmentRescueState) -> dict[str, Any]:
    """HITL gate node — execution pauses BEFORE this node via `interrupt_before`."""
    started = time.perf_counter()
    decision = state.get("approval_decision", "pending")
    return {
        "trace": _append_trace(
            state,
            agent_name="human_approval_gate",
            started=started,
            summary={
                "decision": decision,
                "selected_option_rank": state.get("selected_option_rank"),
                "approved_by_user_id": state.get("approved_by_user_id"),
            },
        ),
    }


def execute_plan_node(state: ShipmentRescueState) -> dict[str, Any]:
    """Execute ONLY human-approved plan (dispatches via Stage 9 notification layer)."""
    started = time.perf_counter()
    rank = state.get("selected_option_rank") or 1
    recs = state.get("ranked_recommendations") or []
    chosen = next((r for r in recs if r.get("rank") == rank), recs[0] if recs else None)
    return {
        "execution_status": f"executed:{chosen['option_type']}" if chosen else "no_option_executed",
        "trace": _append_trace(
            state,
            agent_name="execution_coordinator",
            started=started,
            summary={"executed_rank": rank, "option": chosen["option_type"] if chosen else None},
        ),
    }


def verify_outcome_node(state: ShipmentRescueState) -> dict[str, Any]:
    """Close rescue case strictly when verification passed; else escalate."""
    started = time.perf_counter()
    passed = state.get("verification_passed")
    outcome = (
        "closed"
        if passed is True
        else "awaiting_verification"
        if passed is None
        else "escalated"
    )
    return {
        "case_outcome": outcome,
        "trace": _append_trace(
            state,
            agent_name="verification_agent",
            started=started,
            summary={"verification_passed": passed, "outcome": outcome},
        ),
    }


def escalate_node(state: ShipmentRescueState) -> dict[str, Any]:
    """Safe terminal fallback when plan is rejected, ungrounded, or fails verification."""
    started = time.perf_counter()
    return {
        "execution_status": "not_executed_escalated",
        "case_outcome": "escalated",
        "trace": _append_trace(
            state,
            agent_name="escalation_handler",
            started=started,
            summary={"reason": state.get("approval_decision", "ungrounded_or_failed")},
        ),
    }
