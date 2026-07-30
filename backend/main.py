"""
RetroSense AI — FastAPI Edge Gateway application entry point.

Startup sequence:
  1. Open SQLite database, create all tables
  2. Instantiate repositories and attach to app state
  3. Start serial reader (real or mock based on config)
  4. Register pipeline callback on the serial reader
  5. Mount Socket.IO ASGI middleware on the FastAPI app
  6. Begin accepting HTTP and WebSocket connections

All application state lives on app.state to keep the module clean and testable.
"""
from __future__ import annotations

import logging
import sys

import socketio
import uvicorn
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError

from utils.config import Config
from database.connection import DatabaseConnection
from database.schema import create_all_tables
from database.repository import TelemetryRepository, AlertRepository, HealthRepository
from api.socket_manager import SocketManager
from services.pipeline import Pipeline
from schemas.command import CommandRequest

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


def create_app() -> tuple[FastAPI, socketio.AsyncServer]:
    """Application factory. Returns (FastAPI app, Socket.IO server)."""
    cfg = Config()
    sock_mgr = SocketManager(cors_origin=cfg.CORS_ORIGIN)

    app = FastAPI(
        title="RetroSense AI Edge Gateway",
        version="0.1.0",
        description="IoT Edge Gateway for industrial machine monitoring.",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[cfg.CORS_ORIGIN],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ---------- Lifecycle ----------

    @app.on_event("startup")
    async def startup() -> None:
        # Database
        db_conn = DatabaseConnection(cfg.DB_PATH)
        db_ctx  = db_conn.get_db()
        db      = await db_ctx.__aenter__()
        app.state.db_ctx  = db_ctx
        app.state.db      = db
        await create_all_tables(db)

        # Repositories
        app.state.telemetry_repo = TelemetryRepository(db)
        app.state.alert_repo     = AlertRepository(db)
        app.state.health_repo    = HealthRepository(db)

        # Serial reader
        if cfg.USE_MOCK_SERIAL:
            from serial.mock_reader import MockSerialReader
            reader = MockSerialReader(interval_s=1.0)
        else:
            from serial.reader import SerialReader  # type: ignore[assignment]
            reader = SerialReader(port=cfg.SERIAL_PORT, baud_rate=cfg.BAUD_RATE)

        app.state.serial_reader = reader

        pipeline = Pipeline(db=db, broadcaster=sock_mgr.broadcast)
        reader.on_packet(pipeline.handle_packet)
        await reader.start()

        logger.info(
            "RetroSense AI started — serial=%s db=%s",
            "mock" if cfg.USE_MOCK_SERIAL else cfg.SERIAL_PORT,
            cfg.DB_PATH,
        )

    @app.on_event("shutdown")
    async def shutdown() -> None:
        if hasattr(app.state, "serial_reader"):
            await app.state.serial_reader.stop()
        if hasattr(app.state, "db_ctx"):
            await app.state.db_ctx.__aexit__(None, None, None)
        logger.info("RetroSense AI stopped")

    # ---------- REST Endpoints ----------

    @app.get("/api/telemetry")
    async def get_telemetry(limit: int = 60):
        return await app.state.telemetry_repo.get_recent(limit)

    @app.get("/api/alerts")
    async def get_alerts(limit: int = 100, offset: int = 0):
        return await app.state.alert_repo.get_all(limit, offset)

    @app.get("/api/health-history")
    async def get_health_history(machine: str = "LATHE", hours: int = 1):
        return await app.state.health_repo.get_history(machine, hours)

    @app.post("/api/command")
    async def post_command(request: Request):
        body = await request.json()
        try:
            cmd = CommandRequest(**body)
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail=str(exc))

        reader = app.state.serial_reader
        if cmd.cmd == "SET_MACHINE" and cmd.machine:
            if hasattr(reader, "set_machine"):
                reader.set_machine(cmd.machine)
            else:
                _write_serial(reader, {"cmd": "SET_MACHINE", "machine": cmd.machine})

        elif cmd.cmd == "SET_FAULT" and cmd.fault:
            if hasattr(reader, "set_fault"):
                reader.set_fault(cmd.fault)
            else:
                _write_serial(reader, {"cmd": "SET_FAULT", "fault": cmd.fault})

        elif cmd.cmd == "RESET_FAULT":
            if hasattr(reader, "reset_fault"):
                reader.reset_fault()
            else:
                _write_serial(reader, {"cmd": "RESET_FAULT"})

        return {"status": "ok", "cmd": cmd.cmd}

    @app.get("/api/status")
    async def get_status():
        return {"status": "running", "version": "0.1.0"}

    return app, sock_mgr.sio


def _write_serial(reader, payload: dict) -> None:
    """Send a JSON command line to a real serial reader's transport."""
    import json
    if hasattr(reader, "_transport") and reader._transport:
        reader._transport.write((json.dumps(payload) + "\n").encode())


# ---------- Application Instances ----------
app, sio = create_app()
combined_app = socketio.ASGIApp(sio, other_asgi_app=app)


if __name__ == "__main__":
    cfg = Config()
    uvicorn.run(
        "main:combined_app",
        host=cfg.HOST,
        port=cfg.PORT,
        reload=False,
        log_level="info",
    )
