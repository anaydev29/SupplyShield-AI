"""Route comparison and cached ambient weather endpoints."""

from fastapi import APIRouter, Depends, Query

from app.core.config import get_settings
from app.models.tenancy import User
from app.schemas.matching import (
    RouteCompareRequest,
    RouteCompareResponse,
    RouteOption,
    WeatherContextResponse,
)
from app.security.dependencies import get_current_user
from integrations.routing import RoutingAdapter
from integrations.weather import WeatherAdapter

router = APIRouter(tags=["logistics"])


@router.post(
    "/routes/compare",
    response_model=RouteCompareResponse,
    summary="Compare direct vs bypass routes (local OSRM or offline estimate)",
)
def compare_routes(
    payload: RouteCompareRequest,
    _current_user: User = Depends(get_current_user),
) -> RouteCompareResponse:
    settings = get_settings()
    adapter = RoutingAdapter(mode=settings.osrm_mode)
    raw = adapter.compare_routes(
        origin_lat=payload.origin_lat,
        origin_lng=payload.origin_lng,
        dest_lat=payload.dest_lat,
        dest_lng=payload.dest_lng,
        congestion_delay_minutes=payload.congestion_delay_minutes,
    )
    options = [RouteOption(**item) for item in raw]
    recommended = min(options, key=lambda opt: opt.estimated_minutes).route_id
    return RouteCompareResponse(options=options, recommended_route_id=recommended)


@router.get(
    "/weather",
    response_model=WeatherContextResponse,
    summary="Fetch ambient weather (cached Open-Meteo or offline synthetic fixture)",
)
def get_weather(
    lat: float = Query(ge=-90.0, le=90.0),
    lng: float = Query(ge=-180.0, le=180.0),
    _current_user: User = Depends(get_current_user),
) -> WeatherContextResponse:
    settings = get_settings()
    adapter = WeatherAdapter(mode=settings.weather_mode)
    return WeatherContextResponse(**adapter.get_current(lat, lng))
