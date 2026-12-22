"""LangGraph StateGraph builder for the SupplyShield AI rescue workflow."""

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from agents.nodes import (
    buyer_discovery_node,
    escalate_node,
    execute_plan_node,
    human_approval_node,
    monitor_node,
    rescue_planner_node,
    route_optimization_node,
    spoilage_risk_node,
    verify_outcome_node,
    warehouse_discovery_node,
)
from agents.state import ShipmentRescueState

DEFAULT_RISK_THRESHOLD = 50.0


def _route_after_risk(state: ShipmentRescueState) -> str:
    threshold = float(state.get("risk_threshold", DEFAULT_RISK_THRESHOLD))
    score = float((state.get("spoilage_risk") or {}).get("risk_score", 0.0))
    if score >= threshold:
        return "investigate"
    return "no_action"


def _route_after_planning(state: ShipmentRescueState) -> str:
    grounding = state.get("grounding_check") or {}
    recs = state.get("ranked_recommendations") or []
    if not recs or not grounding.get("passed", False):
        return "escalate"
    return "human_approval"


def _route_after_approval(state: ShipmentRescueState) -> str:
    if state.get("approval_decision") == "approved":
        return "execute_plan"
    return "escalate"


def build_rescue_graph(checkpointer: BaseCheckpointSaver | None = None):
    """Compile the stateful LangGraph rescue workflow with HITL pause before approval."""
    builder = StateGraph(ShipmentRescueState)

    builder.add_node("monitor", monitor_node)
    builder.add_node("assess_spoilage_risk", spoilage_risk_node)
    builder.add_node("warehouse_discovery", warehouse_discovery_node)
    builder.add_node("buyer_discovery", buyer_discovery_node)
    builder.add_node("route_optimization", route_optimization_node)
    builder.add_node("rescue_planner", rescue_planner_node)
    builder.add_node("human_approval", human_approval_node)
    builder.add_node("execute_plan", execute_plan_node)
    builder.add_node("verify_outcome", verify_outcome_node)
    builder.add_node("escalate", escalate_node)

    builder.add_edge(START, "monitor")
    builder.add_edge("monitor", "assess_spoilage_risk")
    builder.add_conditional_edges(
        "assess_spoilage_risk",
        _route_after_risk,
        {"investigate": "warehouse_discovery", "no_action": END},
    )
    builder.add_edge("warehouse_discovery", "buyer_discovery")
    builder.add_edge("buyer_discovery", "route_optimization")
    builder.add_edge("route_optimization", "rescue_planner")
    builder.add_conditional_edges(
        "rescue_planner",
        _route_after_planning,
        {"human_approval": "human_approval", "escalate": "escalate"},
    )
    builder.add_conditional_edges(
        "human_approval",
        _route_after_approval,
        {"execute_plan": "execute_plan", "escalate": "escalate"},
    )
    builder.add_edge("execute_plan", "verify_outcome")
    builder.add_edge("verify_outcome", END)
    builder.add_edge("escalate", END)

    return builder.compile(
        checkpointer=checkpointer or MemorySaver(),
        interrupt_before=["human_approval"],
    )
