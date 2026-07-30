"""
SocketManager — wraps python-socketio AsyncServer.

Provides a clean broadcast(event, data) interface consumed by the Pipeline.
The underlying socket.io server is exposed via .sio for ASGI mounting.
"""
from __future__ import annotations

import logging
import socketio

logger = logging.getLogger(__name__)


class SocketManager:
    """Manages the Socket.IO server and provides a broadcast interface."""

    def __init__(self, cors_origin: str) -> None:
        self.sio = socketio.AsyncServer(
            async_mode="asgi",
            cors_allowed_origins=cors_origin,
            logger=False,
            engineio_logger=False,
        )
        self._register_events()

    def _register_events(self) -> None:
        @self.sio.event
        async def connect(sid: str, environ: dict) -> None:
            logger.info("Dashboard connected: %s", sid)

        @self.sio.event
        async def disconnect(sid: str) -> None:
            logger.info("Dashboard disconnected: %s", sid)

    async def broadcast(self, event: str, data: dict) -> None:
        """Emit an event to all connected Socket.IO clients."""
        await self.sio.emit(event, data)
