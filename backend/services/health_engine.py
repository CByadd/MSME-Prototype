"""
Health Engine — deterministic, explainable machine health scoring.

Algorithm:
    score = 100 - sum(penalties)
    score is clamped to [0, 100]

Penalties are applied for sensor readings exceeding engineering thresholds.
Each penalty is named and individually capped so the breakdown is auditable.
No ML or probabilistic models — every result is reproducible from inputs alone.
"""
from __future__ import annotations

from schemas.telemetry import TelemetryPacket
from schemas.health import HealthResult

# ---------- Engineering Thresholds ----------
# Temperature
TEMP_WARN_C       = 60.0   # °C — penalty begins
TEMP_CRIT_C       = 80.0   # °C — maximum penalty
MAX_TEMP_PENALTY  = 35.0

# Vibration
VIB_WARN_MMS2     = 0.5    # mm/s²
VIB_CRIT_MMS2     = 1.2    # mm/s²
MAX_VIB_PENALTY   = 30.0

# Current
CURR_WARN_A       = 8.0    # A
CURR_CRIT_A       = 12.0   # A
MAX_CURR_PENALTY  = 25.0

# Sensor failure — forces score to zero
SENSOR_FAIL_PENALTY = 100.0


def _linear_penalty(value: float, warn: float, crit: float, max_penalty: float) -> float:
    """
    Returns a linearly interpolated penalty between 0 and max_penalty.

    0 when value <= warn
    max_penalty when value >= crit
    Linear interpolation in between.
    """
    if value <= warn:
        return 0.0
    if value >= crit:
        return max_penalty
    ratio = (value - warn) / (crit - warn)
    return round(ratio * max_penalty, 2)


class HealthEngine:
    """
    Calculates machine health score from a single telemetry packet.

    Stateless — the same inputs always produce the same output.
    """

    def calculate(self, packet: TelemetryPacket) -> HealthResult:
        """
        Compute health score and penalty breakdown for one telemetry packet.

        Returns a HealthResult with score in [0.0, 100.0] and named penalties.
        """
        if not packet.valid:
            return HealthResult(
                score=0.0,
                machine=packet.machine,
                penalties={"sensor_failure": SENSOR_FAIL_PENALTY},
            )

        penalties: dict[str, float] = {}

        if packet.temperature is not None:
            p = _linear_penalty(packet.temperature, TEMP_WARN_C, TEMP_CRIT_C, MAX_TEMP_PENALTY)
            if p > 0:
                penalties["high_temperature"] = p

        if packet.vibration is not None:
            p = _linear_penalty(packet.vibration, VIB_WARN_MMS2, VIB_CRIT_MMS2, MAX_VIB_PENALTY)
            if p > 0:
                penalties["high_vibration"] = p

        if packet.current is not None:
            p = _linear_penalty(packet.current, CURR_WARN_A, CURR_CRIT_A, MAX_CURR_PENALTY)
            if p > 0:
                penalties["high_current"] = p

        total_penalty = sum(penalties.values())
        score = max(0.0, round(100.0 - total_penalty, 1))

        return HealthResult(score=score, machine=packet.machine, penalties=penalties)
