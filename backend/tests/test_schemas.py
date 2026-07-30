"""Tests for Pydantic schema validation."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from schemas.telemetry import TelemetryPacket
from schemas.command import CommandRequest


def test_valid_telemetry_packet():
    p = TelemetryPacket(
        machine="LATHE", state="RUNNING", fault="HEALTHY",
        timestamp=1, temperature=42.0, rpm=1450.0,
        current=5.2, vibration=0.15, pressure=1.4,
    )
    assert p.machine == "LATHE"
    assert p.state == "RUNNING"
    assert p.valid is True


def test_machine_name_uppercased():
    p = TelemetryPacket(machine="lathe", state="idle", fault="healthy", timestamp=0)
    assert p.machine == "LATHE"
    assert p.state == "IDLE"
    assert p.fault == "HEALTHY"


def test_invalid_machine_raises():
    with pytest.raises(Exception):
        TelemetryPacket(machine="UNKNOWN_MACHINE", state="RUNNING", fault="HEALTHY", timestamp=0)


def test_invalid_state_raises():
    with pytest.raises(Exception):
        TelemetryPacket(machine="LATHE", state="EXPLODING", fault="HEALTHY", timestamp=0)


def test_invalid_fault_raises():
    with pytest.raises(Exception):
        TelemetryPacket(machine="LATHE", state="RUNNING", fault="ALIEN_ATTACK", timestamp=0)


def test_optional_sensors_default_none():
    p = TelemetryPacket(machine="PUMP", state="BOOT", fault="HEALTHY", timestamp=0, valid=False)
    assert p.temperature is None
    assert p.rpm is None


def test_valid_command_set_machine():
    cmd = CommandRequest(cmd="SET_MACHINE", machine="CONVEYOR")
    assert cmd.machine == "CONVEYOR"


def test_valid_command_reset_fault():
    cmd = CommandRequest(cmd="RESET_FAULT")
    assert cmd.machine is None
    assert cmd.fault is None


def test_invalid_command_raises():
    with pytest.raises(Exception):
        CommandRequest(cmd="EXPLODE")
