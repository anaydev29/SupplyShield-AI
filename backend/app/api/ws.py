"""Authenticated, organization-isolated WebSocket live telemetry endpoint."""

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect, status

from app.core.exceptions import UnauthorizedError
from app.security.tokens import decode_token
from app.services.realtime_hub import telemetry_hub

ws_router = APIRouter(tags=["realtime"])


@ws_router.websocket("/ws/shipments/live")
async def shipments_live_ws(
    websocket: WebSocket,
    token: str | None = Query(default=None),
) -> None:
    """Stream live telemetry events strictly within the caller's organization."""
    if not token:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    try:
        payload = decode_token(token, expected_type="access")
    except UnauthorizedError:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    org_id = payload["org"]
    await telemetry_hub.connect(org_id, websocket)
    try:
        while True:
            # Keep connection alive; clients may send ping frames/text.
            await websocket.receive_text()
    except WebSocketDisconnect:
        telemetry_hub.disconnect(org_id, websocket)
