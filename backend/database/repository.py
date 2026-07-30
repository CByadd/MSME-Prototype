"""
Data access repositories — one class per SQLite table domain.

All methods are async and require a live aiosqlite.Connection.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

import aiosqlite


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class TelemetryRepository:
    """Read/write operations for the `telemetry` table."""

    def __init__(self, db: aiosqlite.Connection) -> None:
        self._db = db

    async def insert_telemetry(self, packet: dict[str, Any]) -> int:
        """Insert one telemetry packet. Returns the new row id."""
        cursor = await self._db.execute(
            """INSERT INTO telemetry
               (received_at, machine, state, fault,
                temperature, rpm, current, vibration, pressure, valid, tick)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                packet.get("received_at", _now_iso()),
                packet["machine"],
                packet["state"],
                packet["fault"],
                packet.get("temperature"),
                packet.get("rpm"),
                packet.get("current"),
                packet.get("vibration"),
                packet.get("pressure"),
                int(packet.get("valid", True)),
                packet.get("timestamp", 0),
            ),
        )
        await self._db.commit()
        return cursor.lastrowid  # type: ignore[return-value]

    async def get_recent(self, limit: int = 60) -> list[dict[str, Any]]:
        """Return the most recent `limit` rows ordered oldest-first."""
        cursor = await self._db.execute(
            "SELECT * FROM telemetry ORDER BY id DESC LIMIT ?", (limit,)
        )
        rows = await cursor.fetchall()
        return [dict(r) for r in reversed(rows)]

    async def get_by_machine(self, machine: str, limit: int = 300) -> list[dict[str, Any]]:
        """Return recent rows filtered by machine, oldest-first."""
        cursor = await self._db.execute(
            "SELECT * FROM telemetry WHERE machine=? ORDER BY id DESC LIMIT ?",
            (machine, limit),
        )
        rows = await cursor.fetchall()
        return [dict(r) for r in reversed(rows)]


class AlertRepository:
    """Read/write operations for the `alerts` table."""

    def __init__(self, db: aiosqlite.Connection) -> None:
        self._db = db

    async def insert_alert(self, machine: str, severity: str, description: str) -> int:
        """Insert one alert record. Returns the new row id."""
        cursor = await self._db.execute(
            "INSERT INTO alerts (created_at, machine, severity, description) VALUES (?, ?, ?, ?)",
            (_now_iso(), machine, severity, description),
        )
        await self._db.commit()
        return cursor.lastrowid  # type: ignore[return-value]

    async def get_all(self, limit: int = 100, offset: int = 0) -> list[dict[str, Any]]:
        """Return alerts newest-first."""
        cursor = await self._db.execute(
            "SELECT * FROM alerts ORDER BY id DESC LIMIT ? OFFSET ?",
            (limit, offset),
        )
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]

    async def acknowledge(self, alert_id: int) -> None:
        """Mark an alert as acknowledged."""
        await self._db.execute(
            "UPDATE alerts SET acknowledged=1 WHERE id=?", (alert_id,)
        )
        await self._db.commit()


class HealthRepository:
    """Read/write operations for the `health_history` table."""

    def __init__(self, db: aiosqlite.Connection) -> None:
        self._db = db

    async def insert_health(self, machine: str, score: float, penalties: dict) -> int:
        """Insert one health record. Returns the new row id."""
        cursor = await self._db.execute(
            "INSERT INTO health_history (recorded_at, machine, score, penalties) VALUES (?,?,?,?)",
            (_now_iso(), machine, score, json.dumps(penalties)),
        )
        await self._db.commit()
        return cursor.lastrowid  # type: ignore[return-value]

    async def get_history(self, machine: str, hours: int = 1) -> list[dict[str, Any]]:
        """Return health records for `machine` over the past `hours` hours."""
        cursor = await self._db.execute(
            """SELECT * FROM health_history
               WHERE machine=?
                 AND recorded_at >= datetime('now', ? || ' hours')
               ORDER BY id ASC""",
            (machine, f"-{hours}"),
        )
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]


class MachineStateRepository:
    """Write operations for the `machine_state` snapshot table."""

    def __init__(self, db: aiosqlite.Connection) -> None:
        self._db = db

    async def upsert(self, machine: str, state: str, fault: str, uptime_s: int) -> None:
        """Insert a new machine-state snapshot (append-only log)."""
        await self._db.execute(
            """INSERT INTO machine_state (updated_at, machine, state, fault, uptime_s)
               VALUES (?,?,?,?,?)""",
            (_now_iso(), machine, state, fault, uptime_s),
        )
        await self._db.commit()
