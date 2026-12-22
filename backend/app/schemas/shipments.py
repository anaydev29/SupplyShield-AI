"""Pydantic schemas for shipment CRUD, status updates, and telemetry ingestion."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.db.enums import DataSource, ShipmentStatus


class ShipmentItemCreate(BaseModel):
    product_id: str
    quantity_kg: float = Field(gt=0.0, le=200_000.0)
    initial_grade: str = Field(default="A", min_length=1, max_length=40)
    harvested_at: datetime | None = None


class ShipmentItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    product_id: str
    quantity_kg: float
    initial_grade: str
    harvested_at: datetime | None


class ShipmentCreateRequest(BaseModel):
    shipment_code: str = Field(min_length=3, max_length=40, pattern=r"^[A-Z0-9-]+$")
    vehicle_id: str | None = None
    origin_name: str = Field(min_length=2, max_length=160)
    origin_lat: float = Field(ge=-90.0, le=90.0)
    origin_lng: float = Field(ge=-180.0, le=180.0)
    destination_name: str = Field(min_length=2, max_length=160)
    destination_lat: float = Field(ge=-90.0, le=90.0)
    destination_lng: float = Field(ge=-180.0, le=180.0)
    eta_original: datetime | None = None
    data_source: DataSource = DataSource.SYNTHETIC_DEMO
    items: list[ShipmentItemCreate] = Field(min_length=1)


class ShipmentStatusUpdateRequest(BaseModel):
    status: ShipmentStatus
    reason: str | None = Field(default=None, max_length=240)


class GpsEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    shipment_id: str
    latitude: float
    longitude: float
    speed_kmh: float | None
    recorded_at: datetime
    data_source: DataSource


class SensorReadingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    shipment_id: str
    temperature_c: float
    humidity_pct: float | None
    reefer_fault: bool
    recorded_at: datetime
    data_source: DataSource


class ShipmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    organization_id: str
    shipment_code: str
    vehicle_id: str | None
    origin_name: str
    origin_lat: float
    origin_lng: float
    destination_name: str
    destination_lat: float
    destination_lng: float
    status: ShipmentStatus
    dispatched_at: datetime | None
    eta_original: datetime | None
    eta_current: datetime | None
    data_source: DataSource
    items: list[ShipmentItemResponse] = Field(default_factory=list)


class ShipmentDetailResponse(ShipmentResponse):
    latest_gps: GpsEventResponse | None = None
    latest_sensor: SensorReadingResponse | None = None


class TelemetryIngestRequest(BaseModel):
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    speed_kmh: float | None = Field(default=None, ge=0.0, le=200.0)
    temperature_c: float = Field(ge=-50.0, le=70.0)
    humidity_pct: float | None = Field(default=None, ge=0.0, le=100.0)
    reefer_fault: bool = False
    eta_current: datetime | None = None
    recorded_at: datetime | None = None
    data_source: DataSource = DataSource.SYNTHETIC_DEMO


class TelemetryAlert(BaseModel):
    code: str
    severity: str
    message: str


class TelemetryIngestResponse(BaseModel):
    shipment_id: str
    shipment_status: ShipmentStatus
    gps_event: GpsEventResponse
    sensor_reading: SensorReadingResponse
    delay_minutes: int
    alerts: list[TelemetryAlert]


class TelemetryHistoryResponse(BaseModel):
    shipment_id: str
    gps_events: list[GpsEventResponse]
    sensor_readings: list[SensorReadingResponse]
