"""
Alert Engine — evaluates telemetry packets and emits structured alert records.

Rules (evaluated in priority order):
  1. Sensor failure → CRITICAL
  2. Active fault (non-HEALTHY) → CRITICAL
  3. Health score < 50 → CRITICAL
  4. Health score 50–75 → WARNING
  5. High temperature (> 75°C) → WARNING

Deduplication:
  The same alert type for the same machine is suppressed for COOLDOWN_S seconds
  to prevent alert storms during prolonged fault conditions.
"""
from __future__ import annotations

import time
from schemas.telemetry import TelemetryPacket
from schemas.health import HealthResult

COOLDOWN_S = 60.0
HIGH_TEMP_WARN_C = 75.0
HEALTH_CRITICAL_THRESHOLD = 50.0
HEALTH_WARNING_THRESHOLD  = 75.0


class AlertEngine:
    """Evaluates one (packet, health) pair and returns zero or more alert dicts."""

    def __init__(self) -> None:
        # (machine, alert_type) → last triggered epoch seconds
        self._last_triggered: dict[tuple[str, str], float] = {}

    def evaluate(self, packet: TelemetryPacket, health: HealthResult) -> list[dict]:
        """
        Return a list of alert dicts ready for AlertRepository.insert_alert().

        Each dict has keys: machine, severity, description.
        """
        alerts: list[dict] = []
        now = time.time()

        def _emit(alert_type: str, severity: str, description: str) -> None:
            key = (packet.machine, alert_type)
            if now - self._last_triggered.get(key, 0.0) >= COOLDOWN_S:
                self._last_triggered[key] = now
                alerts.append({
                    "machine":     packet.machine,
                    "severity":    severity,
                    "description": description,
                })

        # Rule 1: sensor failure
        if not packet.valid:
            _emit(
                "sensor_failure", "CRITICAL",
                f"[{packet.machine}] Sensor failure — all readings invalid",
            )
            return alerts  # No further evaluation without valid readings

        # Rule 2: active fault
        if packet.fault not in ("HEALTHY", ""):
            fault_label = packet.fault.replace("_", " ").title()
            _emit(
                f"fault_{packet.fault}", "CRITICAL",
                f"[{packet.machine}] Fault active: {fault_label}",
            )

        # Rule 3 & 4: health score thresholds
        if health.score < HEALTH_CRITICAL_THRESHOLD:
            _emit(
                "health_critical", "CRITICAL",
                f"[{packet.machine}] Health critical: {health.score:.0f}%",
            )
        elif health.score < HEALTH_WARNING_THRESHOLD:
            _emit(
                "health_warning", "WARNING",
                f"[{packet.machine}] Health degraded: {health.score:.0f}%",
            )

        # Rule 5: high temperature
        if packet.temperature is not None and packet.temperature > HIGH_TEMP_WARN_C:
            _emit(
                "high_temperature", "WARNING",
                f"[{packet.machine}] High temperature: {packet.temperature:.1f}°C",
            )

        return alerts
