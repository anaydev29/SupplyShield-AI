"""Pydantic schemas for perishable product catalog."""

from pydantic import BaseModel, ConfigDict, Field

from app.db.enums import TempZone


class ProductCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    category: str = Field(min_length=2, max_length=80)
    temp_zone: TempZone
    optimal_temp_min_c: float = Field(ge=-40.0, le=40.0)
    optimal_temp_max_c: float = Field(ge=-40.0, le=50.0)
    optimal_humidity_min_pct: float = Field(default=60.0, ge=0.0, le=100.0)
    optimal_humidity_max_pct: float = Field(default=95.0, ge=0.0, le=100.0)
    typical_shelf_life_hours: int = Field(gt=0, le=8760)


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    category: str
    temp_zone: TempZone
    optimal_temp_min_c: float
    optimal_temp_max_c: float
    optimal_humidity_min_pct: float
    optimal_humidity_max_pct: float
    typical_shelf_life_hours: int
