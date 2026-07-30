"""
Pipeline — orchestrates the full telemetry processing pipeline.

Processing order per packet:
  1. MachineProcessor  → validate raw dict → TelemetryPacket
  2. HealthEngine      → compute health score
  3. AlertEngine       → evaluate alert rules
  4. TelemetryRepository → persist packet
  5. AlertRepository   → persist any new alerts
  6. HealthRepository  → persist health record (sampled every 10 ticks)
  7. MachineStateRepository → update state snapshot
  8. Socket.IO broadcaster → emit 'telemetry' event to dashboard

Each step is independently testable. The Pipeline is the only class that
knows about all services — it is deliberately a thin orchestrator.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Callable, Awaitable

import aiosqlite

from schemas.telemetry import TelemetryPacket
from services.machine_processor import MachineProcessor
from services.health_engine import HealthEngine
from services.alert_engine import AlertEngine
from database.repository import (
    TelemetryRepository,
    AlertRepository,
    HealthRepository,
    MachineStateRepository,
)

logger = logging.getLogger(__name__)

# Sample health history every N packets to limit write amplification
HEALTH_SAMPLE_EVERY = 10


class Pipeline:
    """Full telemetry processing pipeline. Instantiated once per application."""

    def __init__(
        self,
        db: aiosqlite.Connection,
        broadcaster: Callable[[str, dict], Awaitable[None]],
    ) -> None:
        self._processor  = MachineProcessor()
        self._health_eng = HealthEngine()
        self._alert_eng  = AlertEngine()

        self._telemetry_repo = TelemetryRepository(db)
        self._alert_repo     = AlertRepository(db)
        self._health_repo    = HealthRepository(db)
        self._state_repo     = MachineStateRepository(db)

        self._broadcaster = broadcaster
        self._uptime_s    = 0

    async def handle_packet(self, raw: dict) -> None:
        """Process one raw serial packet through the complete pipeline."""
        packet = self._processor.process(raw)
        if packet is None:
            return  # Malformed — already logged by processor

        # Step 2: Health score
        health = self._health_eng.calculate(packet)

        # Step 3: Alert evaluation
        new_alerts = self._alert_eng.evaluate(packet, health)

        # Step 4: Persist telemetry
        received_at = datetime.now(timezone.utc).isoformat()
        await self._telemetry_repo.insert_telemetry(
            {**packet.model_dump(), "received_at": received_at}
        )

        # Step 5: Persist alerts
        for alert in new_alerts:
            await self._alert_repo.insert_alert(
                alert["machine"], alert["severity"], alert["description"]
            )

        # Step 6: Persist health (sampled)
        if packet.timestamp % HEALTH_SAMPLE_EVERY == 0:
            await self._health_repo.insert_health(
                packet.machine, health.score, health.penalties
            )

        # Step 7: Update machine state
        if packet.state == "RUNNING":
            self._uptime_s += 1
        await self._state_repo.upsert(
            packet.machine, packet.state, packet.fault, self._uptime_s
        )

        # Step 8: Broadcast via Socket.IO
        payload: dict = {
            **packet.model_dump(),
            "health_score":     health.score,
            "health_penalties": health.penalties,
            "alerts":           new_alerts,
            "received_at":      received_at,
        }
        await self._broadcaster("telemetry", payload)
        logger.debug(
            "Pipeline: machine=%s state=%s health=%.1f alerts=%d",
            packet.machine, packet.state, health.score, len(new_alerts),
        )
