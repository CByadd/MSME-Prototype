"""Tests for the Alert Engine severity rules and deduplication."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from services.alert_engine import AlertEngine, COOLDOWN_S
from schemas.telemetry import TelemetryPacket
from schemas.health import HealthResult


def make_packet(**kw) -> TelemetryPacket:
    defaults = dict(
        machine="LATHE", state="RUNNING", fault="HEALTHY", timestamp=1,
        temperature=42.0, rpm=1450.0, current=5.2, vibration=0.15,
        pressure=1.4, valid=True,
    )
    defaults.update(kw)
    return TelemetryPacket(**defaults)


def healthy_result(machine: str = "LATHE") -> HealthResult:
    return HealthResult(score=100.0, machine=machine, penalties={})


def test_no_alerts_for_healthy_machine():
    eng = AlertEngine()
    alerts = eng.evaluate(make_packet(), healthy_result())
    assert alerts == []


def test_sensor_failure_emits_critical():
    eng = AlertEngine()
    alerts = eng.evaluate(
        make_packet(valid=False, temperature=None, rpm=None,
                    current=None, vibration=None, pressure=None),
        HealthResult(score=0.0, machine="LATHE", penalties={"sensor_failure": 100.0}),
    )
    assert len(alerts) == 1
    assert alerts[0]["severity"] == "CRITICAL"
    assert "Sensor failure" in alerts[0]["description"]


def test_sensor_failure_stops_further_evaluation():
    eng = AlertEngine()
    # Even with critical health, sensor_failure returns only one alert
    alerts = eng.evaluate(
        make_packet(valid=False, temperature=None, rpm=None,
                    current=None, vibration=None, pressure=None),
        HealthResult(score=0.0, machine="LATHE", penalties={"sensor_failure": 100.0}),
    )
    assert len(alerts) == 1


def test_active_fault_emits_critical():
    eng = AlertEngine()
    alerts = eng.evaluate(
        make_packet(fault="MOTOR_OVERLOAD", current=10.0),
        HealthResult(score=75.0, machine="LATHE", penalties={}),
    )
    fault_alerts = [a for a in alerts if "Fault active" in a["description"]]
    assert len(fault_alerts) == 1
    assert fault_alerts[0]["severity"] == "CRITICAL"


def test_health_critical_threshold():
    eng = AlertEngine()
    alerts = eng.evaluate(
        make_packet(),
        HealthResult(score=40.0, machine="LATHE", penalties={"high_vibration": 60.0}),
    )
    severities = [a["severity"] for a in alerts]
    assert "CRITICAL" in severities


def test_health_warning_threshold():
    eng = AlertEngine()
    alerts = eng.evaluate(
        make_packet(),
        HealthResult(score=65.0, machine="LATHE", penalties={"high_temperature": 35.0}),
    )
    warning_alerts = [a for a in alerts if a["severity"] == "WARNING" and "degraded" in a["description"]]
    assert len(warning_alerts) == 1


def test_high_temperature_warning():
    eng = AlertEngine()
    alerts = eng.evaluate(
        make_packet(temperature=80.0),
        HealthResult(score=80.0, machine="LATHE", penalties={"high_temperature": 20.0}),
    )
    temp_alerts = [a for a in alerts if "High temperature" in a["description"]]
    assert len(temp_alerts) == 1
    assert temp_alerts[0]["severity"] == "WARNING"


def test_cooldown_deduplication(monkeypatch):
    """Same alert type within COOLDOWN_S is suppressed."""
    import services.alert_engine as ae
    call_count = [0]
    base_time = 1000.0

    def fake_time():
        call_count[0] += 1
        return base_time

    monkeypatch.setattr(ae.time, "time", fake_time)
    eng = AlertEngine()

    p = make_packet(fault="BEARING_WEAR")
    h = healthy_result()

    alerts1 = eng.evaluate(p, h)
    alerts2 = eng.evaluate(p, h)  # Same second — should be suppressed

    assert len(alerts1) == 1
    assert len(alerts2) == 0


def test_cooldown_expires_after_timeout(monkeypatch):
    """Alert re-fires after COOLDOWN_S has elapsed."""
    import services.alert_engine as ae
    current_time = [1000.0]

    monkeypatch.setattr(ae.time, "time", lambda: current_time[0])
    eng = AlertEngine()

    p = make_packet(fault="COOLING_FAILURE")
    h = healthy_result()

    alerts1 = eng.evaluate(p, h)
    current_time[0] += COOLDOWN_S + 1  # Advance past cooldown
    alerts2 = eng.evaluate(p, h)

    assert len(alerts1) == 1
    assert len(alerts2) == 1
