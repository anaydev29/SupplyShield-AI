"""Shared typed state passed through the SupplyShield AI LangGraph workflow."""

from typing import Any, Literal, TypedDict


class ShipmentRescueState(TypedDict, total=False):
    """Explicit state contract for all 6 core MVP agents and HITL approval."""

    rescue_case_id: str
    organization_id: str
    shipment_id: str
    shipment_code: str
    product_name: str
    quantity_kg: float
    data_source: str

    origin_lat: float
    origin_lng: float
    dest_lat: float
    dest_lng: float
    current_lat: float
    current_lng: float

    temp_mean_c: float
    temp_max_c: float
    humidity_mean_pct: float
    travel_hours: float
    delay_hours: float
    harvest_age_hours: float
    reefer_fault: bool
    initial_grade: str

    # Computed outputs from specialist agents / deterministic tools
    weather_context: dict[str, Any]
    monitoring_alerts: list[str]
    spoilage_risk: dict[str, Any]
    risk_threshold: float
    warehouse_options: list[dict[str, Any]]
    buyer_match: dict[str, Any]
    route_options: list[dict[str, Any]]

    ranked_recommendations: list[dict[str, Any]]
    narrative_summary: str
    llm_provider: str
    grounding_check: dict[str, Any]

    # Human-in-the-loop gate & execution lifecycle
    approval_decision: Literal["pending", "approved", "rejected"]
    selected_option_rank: int | None
    approved_by_user_id: str | None
    execution_status: str
    verification_passed: bool | None
    case_outcome: str

    # Append-only execution trace recorded per node
    trace: list[dict[str, Any]]
