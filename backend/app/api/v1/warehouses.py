"""Warehouse CRUD and nearby cold-storage discovery endpoints."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.enums import TempZone, UserRole
from app.db.session import get_db
from app.models.tenancy import User
from app.schemas.matching import (
    WarehouseCreateRequest,
    WarehouseMatchResult,
    WarehouseResponse,
)
from app.security.dependencies import get_current_user, require_roles
from app.services.warehouse_service import (
    create_warehouse_with_capacity,
    find_nearby_warehouses,
    list_org_warehouses,
)

router = APIRouter(prefix="/warehouses", tags=["warehouses"])


@router.get("", response_model=list[WarehouseResponse], summary="List caller org warehouses")
def list_warehouses(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[WarehouseResponse]:
    rows = list_org_warehouses(db, organization_id=current_user.organization_id)
    return [WarehouseResponse.model_validate(w) for w in rows]


@router.post(
    "",
    response_model=WarehouseResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a warehouse with initial verified capacity",
)
def create_warehouse(
    payload: WarehouseCreateRequest,
    current_user: User = Depends(require_roles(UserRole.OPS_ADMIN, UserRole.WAREHOUSE_MANAGER)),
    db: Session = Depends(get_db),
) -> WarehouseResponse:
    wh = create_warehouse_with_capacity(db, actor=current_user, payload=payload)
    return WarehouseResponse.model_validate(wh)


@router.get(
    "/nearby",
    response_model=list[WarehouseMatchResult],
    summary="Search temp-compatible nearby cold storage with free capacity",
)
def search_nearby_warehouses(
    lat: float = Query(ge=-90.0, le=90.0),
    lng: float = Query(ge=-180.0, le=180.0),
    temp_zone: TempZone | None = Query(default=None),
    min_kg: float = Query(default=0.0, ge=0.0),
    radius_km: float = Query(default=50.0, gt=0.0, le=500.0),
    days: int = Query(default=1, ge=1, le=90),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[WarehouseMatchResult]:
    return find_nearby_warehouses(
        db,
        organization_id=current_user.organization_id,
        lat=lat,
        lng=lng,
        temp_zone=temp_zone,
        min_capacity_kg=min_kg,
        radius_km=radius_km,
        storage_days=days,
    )
