"""In-memory organization-scoped WebSocket broadcast hub for live telemetry."""

import asyncio
from collections import defaultdict
from typing import Any

from fastapi import WebSocket


class TelemetryBroadcastHub:
    """Routes live shipment updates strictly to connections in the same organization."""

    def __init__(self) -> None:
        self._channels: dict[str, set[WebSocket]] = defaultdict(set)

    async def connect(self, organization_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._channels[organization_id].add(websocket)

    def disconnect(self, organization_id: str, websocket: WebSocket) -> None:
        channel = self._channels.get(organization_id)
        if channel is not None:
            channel.discard(websocket)
            if not channel:
                self._channels.pop(organization_id, None)

    async def broadcast(self, organization_id: str, message: dict[str, Any]) -> None:
        sockets = list(self._channels.get(organization_id, ()))
        stale: list[WebSocket] = []
        for ws in sockets:
            try:
                await ws.send_json(message)
            except Exception:
                stale.append(ws)
        for ws in stale:
            self.disconnect(organization_id, ws)

    def broadcast_threadsafe(self, organization_id: str, message: dict[str, Any]) -> None:
        """Schedule broadcast safely when invoked from a sync FastAPI endpoint."""
        if not self._channels.get(organization_id):
            return
        try:
            loop = asyncio.get_running_loop()
            loop.create_task(self.broadcast(organization_id, message))
        except RuntimeError:
            pass


telemetry_hub = TelemetryBroadcastHub()
