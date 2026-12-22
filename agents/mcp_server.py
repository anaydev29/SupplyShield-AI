"""SupplyShield AI custom MCP tool registry with optional FastMCP server wrapper."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from agents.grounding import validate_recommendations_grounded
from integrations.routing import RoutingAdapter
from integrations.weather import WeatherAdapter
from ml.predictor import predict_spoilage_risk
from ml.schema import GRADE_SCORES, resolve_product_profile
from rag.service import query_food_guidance
from simulators.reefer_sim import generate_telemetry_frames


@dataclass(frozen=True)
class MCPToolSpec:
    name: str
    description: str
    parameters: dict[str, str]
    handler: Callable[..., dict[str, Any]]


def _tool_score_spoilage(
    product_name: str = "Tomato",
    temp_mean_c: float = 18.5,
    travel_hours: float = 8.0,
    delay_hours: float = 9.5,
    humidity_mean_pct: float = 75.0,
    reefer_fault: bool = True,
    initial_grade: str = "A",
) -> dict[str, Any]:
    profile = resolve_product_profile(product_name)
    excess = max(0.0, temp_mean_c - profile.temp_max_c)
    hum_dev = max(
        0.0,
        profile.humidity_min_pct - humidity_mean_pct,
        humidity_mean_pct - profile.humidity_max_pct,
    )
    return predict_spoilage_risk(
        {
            "product_code": float(profile.code),
            "temp_mean_c": temp_mean_c,
            "temp_max_c": temp_mean_c,
            "temp_excess_deg_hrs": round(excess * (travel_hours + delay_hours * 0.7), 2),
            "humidity_mean_pct": humidity_mean_pct,
            "humidity_deviation_pct": round(hum_dev, 2),
            "travel_hours": travel_hours,
            "delay_hours": delay_hours,
            "harvest_age_hours": 12.0,
            "reefer_fault": 1.0 if reefer_fault else 0.0,
            "initial_grade_score": GRADE_SCORES.get(initial_grade.upper(), 0.78),
        }
    )


def _tool_compare_routes(
    origin_lat: float,
    origin_lng: float,
    dest_lat: float,
    dest_lng: float,
    congestion_delay_minutes: int = 0,
) -> dict[str, Any]:
    options = RoutingAdapter(mode="fixture").compare_routes(
        origin_lat=origin_lat,
        origin_lng=origin_lng,
        dest_lat=dest_lat,
        dest_lng=dest_lng,
        congestion_delay_minutes=congestion_delay_minutes,
    )
    return {"options": options}


def _tool_get_weather(lat: float, lng: float) -> dict[str, Any]:
    return WeatherAdapter(mode="fixture").get_current(lat, lng)


def _tool_search_guidance(query: str, product: str | None = None, top_k: int = 3) -> dict[str, Any]:
    return query_food_guidance(query, product=product, top_k=top_k)


def _tool_simulate_telemetry(steps: int = 5, scenario: str = "reefer_fault") -> dict[str, Any]:
    frames = generate_telemetry_frames(steps=steps, scenario=scenario)  # type: ignore[arg-type]
    return {"frames": frames, "data_source": "synthetic_demo"}


def _tool_validate_grounding(
    recommendations: list[dict[str, Any]],
    narrative: str,
    warehouse_options: list[dict[str, Any]],
    buyer_match: dict[str, Any],
    route_options: list[dict[str, Any]],
) -> dict[str, Any]:
    return validate_recommendations_grounded(
        recommendations=recommendations,
        narrative=narrative,
        warehouse_options=warehouse_options,
        buyer_match=buyer_match,
        route_options=route_options,
    )


TOOL_REGISTRY: dict[str, MCPToolSpec] = {
    "score_spoilage_risk": MCPToolSpec(
        name="score_spoilage_risk",
        description="Estimate relative spoilage risk (NOT a microbiological safety guarantee).",
        parameters={
            "product_name": "str",
            "temp_mean_c": "float",
            "travel_hours": "float",
            "delay_hours": "float",
            "reefer_fault": "bool",
        },
        handler=_tool_score_spoilage,
    ),
    "compare_routes": MCPToolSpec(
        name="compare_routes",
        description="Compare original vs bypass corridor routes using offline estimate or OSRM.",
        parameters={
            "origin_lat": "float",
            "origin_lng": "float",
            "dest_lat": "float",
            "dest_lng": "float",
            "congestion_delay_minutes": "int",
        },
        handler=_tool_compare_routes,
    ),
    "get_weather_context": MCPToolSpec(
        name="get_weather_context",
        description="Fetch cached ambient weather context (offline fixture or Open-Meteo).",
        parameters={"lat": "float", "lng": "float"},
        handler=_tool_get_weather,
    ),
    "search_food_guidance": MCPToolSpec(
        name="search_food_guidance",
        description="Retrieve cited non-binding food-handling guidance excerpts from local RAG.",
        parameters={"query": "str", "product": "str|None", "top_k": "int"},
        handler=_tool_search_guidance,
    ),
    "generate_demo_telemetry": MCPToolSpec(
        name="generate_demo_telemetry",
        description="Generate synthetic Bihar->Patna GPS and cold-chain telemetry frames.",
        parameters={"steps": "int", "scenario": "str"},
        handler=_tool_simulate_telemetry,
    ),
    "validate_grounding": MCPToolSpec(
        name="validate_grounding",
        description="Check rescue recommendations and narrative against grounded tool JSON.",
        parameters={
            "recommendations": "list",
            "narrative": "str",
            "warehouse_options": "list",
            "buyer_match": "dict",
            "route_options": "list",
        },
        handler=_tool_validate_grounding,
    ),
}


def list_mcp_tools() -> list[dict[str, Any]]:
    """Return serializable MCP tool catalog metadata."""
    return [
        {"name": spec.name, "description": spec.description, "parameters": spec.parameters}
        for spec in TOOL_REGISTRY.values()
    ]


def build_fastmcp_server():
    """Create a live FastMCP server when optional `fastmcp` package is installed."""
    try:
        from fastmcp import FastMCP
    except ImportError as exc:
        raise RuntimeError(
            "Optional package `fastmcp` is not installed. Run: pip install fastmcp"
        ) from exc

    mcp = FastMCP("SupplyShield AI")
    for spec in TOOL_REGISTRY.values():
        mcp.tool(name=spec.name, description=spec.description)(spec.handler)
    return mcp
