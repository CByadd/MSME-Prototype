"""Tests for the database repository layer."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
import pytest_asyncio
from database.connection import DatabaseConnection
from database.schema import create_all_tables
from database.repository import (
    TelemetryRepository,
    AlertRepository,
    HealthRepository,
    MachineStateRepository,
)


@pytest.mark.asyncio
async def test_insert_and_get_telemetry(tmp_path):
    conn = DatabaseConnection(str(tmp_path / "test.db"))
    async with conn.get_db() as db:
        await create_all_tables(db)
        repo = TelemetryRepository(db)

        row_id = await repo.insert_telemetry({
            "machine": "LATHE", "state": "RUNNING", "fault": "HEALTHY",
            "temperature": 42.0, "rpm": 1450.0, "current": 5.2,
            "vibration": 0.15, "pressure": 1.4, "timestamp": 1,
            "valid": True, "received_at": "2024-01-01T00:00:00+00:00",
        })
        assert row_id > 0

        rows = await repo.get_recent(10)
        assert len(rows) == 1
        assert rows[0]["machine"] == "LATHE"
        assert rows[0]["state"] == "RUNNING"
        assert rows[0]["temperature"] == 42.0


@pytest.mark.asyncio
async def test_insert_multiple_telemetry_ordering(tmp_path):
    conn = DatabaseConnection(str(tmp_path / "test.db"))
    async with conn.get_db() as db:
        await create_all_tables(db)
        repo = TelemetryRepository(db)

        for i in range(5):
            await repo.insert_telemetry({
                "machine": "PUMP", "state": "RUNNING", "fault": "HEALTHY",
                "temperature": 38.0 + i, "rpm": 1800.0, "current": 6.1,
                "vibration": 0.18, "pressure": 3.2, "timestamp": i,
                "valid": True,
            })

        rows = await repo.get_recent(10)
        assert len(rows) == 5
        # Should be oldest-first
        assert rows[0]["tick"] == 0
        assert rows[-1]["tick"] == 4


@pytest.mark.asyncio
async def test_alert_insert_and_get(tmp_path):
    conn = DatabaseConnection(str(tmp_path / "test.db"))
    async with conn.get_db() as db:
        await create_all_tables(db)
        repo = AlertRepository(db)

        aid = await repo.insert_alert("LATHE", "CRITICAL", "High temperature detected")
        assert aid > 0

        alerts = await repo.get_all()
        assert len(alerts) == 1
        assert alerts[0]["severity"] == "CRITICAL"
        assert alerts[0]["machine"] == "LATHE"
        assert alerts[0]["acknowledged"] == 0


@pytest.mark.asyncio
async def test_alert_acknowledge(tmp_path):
    conn = DatabaseConnection(str(tmp_path / "test.db"))
    async with conn.get_db() as db:
        await create_all_tables(db)
        repo = AlertRepository(db)
        aid = await repo.insert_alert("CONVEYOR", "WARNING", "Vibration elevated")
        await repo.acknowledge(aid)
        alerts = await repo.get_all()
        assert alerts[0]["acknowledged"] == 1


@pytest.mark.asyncio
async def test_health_insert_and_history(tmp_path):
    conn = DatabaseConnection(str(tmp_path / "test.db"))
    async with conn.get_db() as db:
        await create_all_tables(db)
        repo = HealthRepository(db)

        hid = await repo.insert_health("LATHE", 85.5, {"high_temperature": 14.5})
        assert hid > 0

        history = await repo.get_history("LATHE", hours=1)
        assert len(history) == 1
        assert history[0]["score"] == 85.5
        assert "high_temperature" in history[0]["penalties"]
