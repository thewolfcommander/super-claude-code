"""WebSocket connection manager for broadcasting messages to connected clients."""

import json
import logging
from dataclasses import dataclass, field

from fastapi import WebSocket

logger = logging.getLogger(__name__)


@dataclass
class ConnectionInfo:
    websocket: WebSocket
    session_id: str | None = None


class WebSocketManager:
    def __init__(self):
        self._connections: dict[str, ConnectionInfo] = {}

    async def connect(self, client_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections[client_id] = ConnectionInfo(websocket=websocket)
        logger.info(f"WebSocket client connected: {client_id}")

    def disconnect(self, client_id: str) -> None:
        self._connections.pop(client_id, None)
        logger.info(f"WebSocket client disconnected: {client_id}")

    def bind_session(self, client_id: str, session_id: str) -> None:
        if client_id in self._connections:
            self._connections[client_id].session_id = session_id

    async def send_json(self, client_id: str, data: dict) -> None:
        conn = self._connections.get(client_id)
        if conn:
            try:
                await conn.websocket.send_json(data)
            except Exception as e:
                logger.error(f"Failed to send to {client_id}: {e}")
                self.disconnect(client_id)

    async def broadcast(self, data: dict, session_id: str | None = None) -> None:
        disconnected = []
        for client_id, conn in self._connections.items():
            if session_id and conn.session_id != session_id:
                continue
            try:
                await conn.websocket.send_json(data)
            except Exception:
                disconnected.append(client_id)
        for cid in disconnected:
            self.disconnect(cid)

    @property
    def active_connections(self) -> int:
        return len(self._connections)


ws_manager = WebSocketManager()
