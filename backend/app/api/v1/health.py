"""Health, readiness, and runtime metadata endpoints."""

from fastapi import APIRouter, Response, status

from app.core.config import get_settings
from app.db.session import check_database_health
from app.schemas.health import HealthResponse, ReadinessResponse, SystemInfoResponse

router = APIRouter(prefix="/health", tags=["health"])

SAFETY_DISCLAIMER = (
    "ML spoilage-risk estimates reflect relative quality-degradation risk only "
    "and do not establish microbiological food safety or replace certified inspections."
)


@router.get("/live", response_model=HealthResponse, summary="Liveness probe")
def health_live() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(status="ok", service=settings.app_name, version=settings.app_version)


@router.get("/ready", response_model=ReadinessResponse, summary="Database readiness probe")
def health_ready(response: Response) -> ReadinessResponse:
    db_ok = check_database_health()
    if not db_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return ReadinessResponse(
        status="ready" if db_ok else "degraded",
        database="ok" if db_ok else "unreachable",
    )


@router.get("/info", response_model=SystemInfoResponse, summary="Runtime configuration summary")
def system_info() -> SystemInfoResponse:
    settings = get_settings()
    return SystemInfoResponse(
        app_name=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
        demo_mode=settings.demo_mode,
        default_currency=settings.default_currency,
        llm_provider=settings.llm_provider,
        weather_mode=settings.weather_mode,
        osrm_mode=settings.osrm_mode,
        safety_disclaimer=SAFETY_DISCLAIMER,
    )
