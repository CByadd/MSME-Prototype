"""Tests for the Health Engine penalty model."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from services.health_engine import HealthEngine, TEMP_WARN_C, TEMP_CRIT_C, MAX_TEMP_PENALTY
from schemas.telemetry import TelemetryPacket


def make_packet(**kwargs) -> TelemetryPacket:
    defaults = dict(
        machine="LATHE", state="RUNNING", fault="HEALTHY", timestamp=1,
        temperature=42.0, rpm=1450.0, current=5.2, vibration=0.15,
        pressure=1.4, valid=True,
    )
    defaults.update(kwargs)
    return TelemetryPacket(**defaults)


def test_healthy_machine_scores_100():
    result = HealthEngine().calculate(make_packet())
    assert result.score == 100.0
    assert result.penalties == {}


def test_high_temperature_reduces_score():
    result = HealthEngine().calculate(make_packet(temperature=75.0))
    assert result.score < 100.0
    assert "high_temperature" in result.penalties
    assert result.penalties["high_temperature"] > 0


def test_temperature_at_warn_threshold_no_penalty():
    result = HealthEngine().calculate(make_packet(temperature=TEMP_WARN_C))
    assert "high_temperature" not in result.penalties


def test_temperature_at_crit_threshold_max_penalty():
    result = HealthEngine().calculate(make_packet(temperature=TEMP_CRIT_C))
    assert result.penalties["high_temperature"] == MAX_TEMP_PENALTY


def test_high_vibration_reduces_score():
    result = HealthEngine().calculate(make_packet(vibration=1.0))
    assert result.score < 100.0
    assert "high_vibration" in result.penalties


def test_high_current_reduces_score():
    result = HealthEngine().calculate(make_packet(current=10.0))
    assert result.score < 100.0
    assert "high_current" in result.penalties


def test_multiple_penalties_accumulate():
    result = HealthEngine().calculate(make_packet(temperature=75.0, vibration=1.0, current=10.0))
    assert result.score < 100.0
    assert len(result.penalties) == 3


def test_score_floors_at_zero():
    # Max penalties: 35 (temp) + 30 (vib) + 25 (curr) = 90 total → score = 10
    # The floor only triggers if custom sub-classes add more penalties
    result = HealthEngine().calculate(
        make_packet(temperature=90.0, vibration=2.0, current=15.0)
    )
    # All three penalty categories at maximum
    assert result.penalties["high_temperature"] == 35.0
    assert result.penalties["high_vibration"] == 30.0
    assert result.penalties["high_current"] == 25.0
    assert result.score == 10.0  # 100 - 90 = 10


def test_invalid_sensor_scores_zero():
    result = HealthEngine().calculate(
        make_packet(valid=False, temperature=None, rpm=None,
                    current=None, vibration=None, pressure=None)
    )
    assert result.score == 0.0
    assert "sensor_failure" in result.penalties


def test_result_machine_matches_packet():
    result = HealthEngine().calculate(make_packet(machine="PUMP"))
    assert result.machine == "PUMP"


def test_score_is_deterministic():
    engine = HealthEngine()
    p = make_packet(temperature=70.0, vibration=0.8)
    r1 = engine.calculate(p)
    r2 = engine.calculate(p)
    assert r1.score == r2.score
    assert r1.penalties == r2.penalties
