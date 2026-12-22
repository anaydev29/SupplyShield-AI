"""Pydantic schemas for health, readiness, and system metadata endpoints."""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str


class ReadinessResponse(BaseModel):
    status: str
    database: str


class SystemInfoResponse(BaseModel):
    app_name: str
    version: str
    environment: str
    demo_mode: bool
    default_currency: str
    llm_provider: str
    weather_mode: str
    osrm_mode: str
    safety_disclaimer: str
