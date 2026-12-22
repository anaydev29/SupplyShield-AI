"""Unit tests for custom MCP tool registry and direct tool invocations."""

from agents.mcp_server import TOOL_REGISTRY, list_mcp_tools


def test_all_six_mcp_tools_registered() -> None:
    catalog = list_mcp_tools()
    names = {item["name"] for item in catalog}
    assert names == {
        "score_spoilage_risk",
        "compare_routes",
        "get_weather_context",
        "search_food_guidance",
        "generate_demo_telemetry",
        "validate_grounding",
    }


def test_mcp_tool_handlers_return_grounded_outputs() -> None:
    risk = TOOL_REGISTRY["score_spoilage_risk"].handler(
        product_name="Tomato",
        temp_mean_c=19.0,
        travel_hours=6.0,
        delay_hours=8.0,
        reefer_fault=True,
    )
    assert risk["is_safety_guarantee"] is False
    assert risk["risk_score"] > 50.0

    weather = TOOL_REGISTRY["get_weather_context"].handler(lat=25.6, lng=85.15)
    assert weather["source"] == "synthetic_fixture"

    routes = TOOL_REGISTRY["compare_routes"].handler(
        origin_lat=25.68,
        origin_lng=85.15,
        dest_lat=25.59,
        dest_lng=85.14,
        congestion_delay_minutes=120,
    )
    assert len(routes["options"]) == 2

    guidance = TOOL_REGISTRY["search_food_guidance"].handler(query="leafy greens chilled")
    assert len(guidance["results"]) >= 1

    telemetry = TOOL_REGISTRY["generate_demo_telemetry"].handler(steps=3, scenario="normal")
    assert len(telemetry["frames"]) == 3
