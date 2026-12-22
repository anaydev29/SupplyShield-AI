"""Aggregate all API v1 routers."""

from fastapi import APIRouter

from app.api.v1 import (
    audit,
    auth,
    buyers,
    health,
    knowledge,
    organizations,
    products,
    rescue,
    risk,
    routes,
    shipments,
    users,
    warehouses,
)

api_v1_router = APIRouter()
api_v1_router.include_router(health.router)
api_v1_router.include_router(auth.router)
api_v1_router.include_router(organizations.router)
api_v1_router.include_router(users.router)
api_v1_router.include_router(products.router)
api_v1_router.include_router(shipments.router)
api_v1_router.include_router(risk.router)
api_v1_router.include_router(warehouses.router)
api_v1_router.include_router(buyers.router)
api_v1_router.include_router(routes.router)
api_v1_router.include_router(rescue.router)
api_v1_router.include_router(audit.router)
api_v1_router.include_router(knowledge.router)
