"""
DDL for all RetroSense SQLite tables.
Call create_all_tables(db) once on application startup.
"""
from __future__ import annotations

import aiosqlite

CREATE_TELEMETRY = """
CREATE TABLE IF NOT EXISTS telemetry (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    received_at TEXT    NOT NULL,
    machine     TEXT    NOT NULL,
    state       TEXT    NOT NULL,
    fault       TEXT    NOT NULL,
    temperature REAL,
    rpm         REAL,
    current     REAL,
    vibration   REAL,
    pressure    REAL,
    valid       INTEGER NOT NULL DEFAULT 1,
    tick        INTEGER NOT NULL DEFAULT 0
);
"""

CREATE_ALERTS = """
CREATE TABLE IF NOT EXISTS alerts (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at   TEXT    NOT NULL,
    machine      TEXT    NOT NULL,
    severity     TEXT    NOT NULL,
    description  TEXT    NOT NULL,
    acknowledged INTEGER NOT NULL DEFAULT 0
);
"""

CREATE_HEALTH_HISTORY = """
CREATE TABLE IF NOT EXISTS health_history (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    recorded_at TEXT    NOT NULL,
    machine     TEXT    NOT NULL,
    score       REAL    NOT NULL,
    penalties   TEXT    NOT NULL
);
"""

CREATE_MACHINE_STATE = """
CREATE TABLE IF NOT EXISTS machine_state (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    updated_at TEXT    NOT NULL,
    machine    TEXT    NOT NULL,
    state      TEXT    NOT NULL,
    fault      TEXT    NOT NULL,
    uptime_s   INTEGER NOT NULL DEFAULT 0
);
"""

_ALL_DDL = (CREATE_TELEMETRY, CREATE_ALERTS, CREATE_HEALTH_HISTORY, CREATE_MACHINE_STATE)


async def create_all_tables(db: aiosqlite.Connection) -> None:
    """Create all tables if they do not already exist."""
    for ddl in _ALL_DDL:
        await db.execute(ddl)
    await db.commit()
