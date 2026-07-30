"""
MachineProcessor — validates raw serial dicts into typed TelemetryPacket objects.

Single responsibility: parse and validate. No storage, no networking.
"""
from __future__ import annotations

import logging
from pydantic import ValidationError
from schemas.telemetry import TelemetryPacket

logger = logging.getLogger(__name__)


class MachineProcessor:
    """Parses and validates raw JSON dicts from the serial layer."""

    def process(self, raw: dict) -> TelemetryPacket | None:
        """
        Parse and validate a raw dict into a TelemetryPacket.

        Returns None if the packet fails validation (malformed packets are
        dropped here; the serial layer logs the raw bytes).
        """
        try:
            return TelemetryPacket(**raw)
        except (ValidationError, TypeError) as exc:
            logger.warning("Packet validation failed: %s | raw=%r", exc, raw)
            return None
