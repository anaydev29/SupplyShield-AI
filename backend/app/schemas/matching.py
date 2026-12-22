"""Pydantic schemas for warehouse search, buyer split matching, routes, and weather."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.db.enums import CommitmentStatus, DataSource, TempZone


class WarehouseCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    city: str = Field(min_length=2, max_length=100)
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    temp_zone: TempZone
    cost_per_kg_day_inr: float = Field(ge=0.0, le=500.0)
    total_capacity_kg: float = Field(gt=0.0)
    available_capacity_kg: float = Field(ge=0.0)
    data_source: DataSource = DataSource.SYNTHETIC_DEMO


class WarehouseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    organization_id: str
    name: str
    city: str
    latitude: float
    longitude: float
    temp_zone: TempZone
    cost_per_kg_day_inr: float
    is_active: bool
    data_source: DataSource


class WarehouseMatchResult(BaseModel):
    warehouse_id: str
    name: str
    city: str
    latitude: float
    longitude: float
    temp_zone: TempZone
    distance_km: float
    available_capacity_kg: float
    total_capacity_kg: float
    estimated_storage_cost_inr: float
    verified_at: datetime
    data_source: DataSource


class BuyerCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    buyer_type: str = Field(default="wholesaler", min_length=2, max_length=60)
    city: str = Field(min_length=2, max_length=100)
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    data_source: DataSource = DataSource.SYNTHETIC_DEMO


class BuyerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    organization_id: str
    name: str
    buyer_type: str
    city: str
    latitude: float
    longitude: float
    is_active: bool
    data_source: DataSource


class PurchaseOrderCreateRequest(BaseModel):
    product_id: str
    requested_qty_kg: float = Field(gt=0.0)
    offered_price_per_kg_inr: float | None = Field(default=None, ge=0.0)
    commitment_status: CommitmentStatus = CommitmentStatus.UNVERIFIED
    needed_by: datetime | None = None
    data_source: DataSource = DataSource.SYNTHETIC_DEMO


class PurchaseOrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    buyer_id: str
    product_id: str
    requested_qty_kg: float
    offered_price_per_kg_inr: float | None
    commitment_status: CommitmentStatus
    needed_by: datetime | None
    data_source: DataSource


class BuyerMatchRequest(BaseModel):
    origin_lat: float = Field(ge=-90.0, le=90.0)
    origin_lng: float = Field(ge=-180.0, le=180.0)
    product_id: str
    quantity_kg: float = Field(gt=0.0)
    max_radius_km: float = Field(default=50.0, gt=0.0, le=500.0)
    include_unverified: bool = True


class BuyerAllocationItem(BaseModel):
    buyer_id: str
    buyer_name: str
    buyer_type: str
    city: str
    purchase_order_id: str
    allocated_qty_kg: float
    distance_km: float
    offered_price_per_kg_inr: float | None
    commitment_status: CommitmentStatus
    data_source: DataSource


class BuyerSplitMatchResponse(BaseModel):
    requested_qty_kg: float
    total_matched_kg: float
    unmatched_kg: float
    coverage_pct: float
    allocations: list[BuyerAllocationItem]
    notice: str


class RouteCompareRequest(BaseModel):
    origin_lat: float = Field(ge=-90.0, le=90.0)
    origin_lng: float = Field(ge=-180.0, le=180.0)
    dest_lat: float = Field(ge=-90.0, le=90.0)
    dest_lng: float = Field(ge=-180.0, le=180.0)
    congestion_delay_minutes: int = Field(default=0, ge=0, le=2880)


class RouteOption(BaseModel):
    route_id: str
    label: str
    distance_km: float
    estimated_minutes: int
    estimated_fuel_cost_inr: float
    time_saved_minutes: int
    source: str
    coordinates: list[list[float]]


class RouteCompareResponse(BaseModel):
    options: list[RouteOption]
    recommended_route_id: str


class WeatherContextResponse(BaseModel):
    latitude: float
    longitude: float
    ambient_temp_c: float
    relative_humidity_pct: float
    precipitation_mm: float
    heat_risk_flag: bool
    source: str
    attribution: str
