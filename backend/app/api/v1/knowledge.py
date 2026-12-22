"""Knowledge RAG search and MCP tool catalog discovery endpoints."""

from typing import Any

from fastapi import APIRouter, Depends, Query

from agents.mcp_server import list_mcp_tools
from agents.observability import tracing_hook
from app.models.tenancy import User
from app.security.dependencies import get_current_user
from rag.service import query_food_guidance

router = APIRouter(tags=["knowledge-and-mcp"])


@router.get(
    "/knowledge/search",
    summary="Search cited non-binding food-handling guidance (local RAG)",
)
def search_knowledge(
    q: str = Query(min_length=2, max_length=200),
    product: str | None = Query(default=None),
    top_k: int = Query(default=3, ge=1, le=5),
    _current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    return query_food_guidance(q, product=product, top_k=top_k)


@router.get(
    "/mcp/tools",
    summary="List registered SupplyShield AI MCP tools and observability status",
)
def get_mcp_tool_catalog(
    _current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    return {
        "server_name": "SupplyShield AI",
        "tools": list_mcp_tools(),
        "observability": tracing_hook.status,
    }
