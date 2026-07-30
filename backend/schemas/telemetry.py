"""
Pydantic schemas for telemetry data.

TelemetryPacket: validated inbound serial packet from Arduino.
TelemetryResponse: outbound API response model.
"""
from __future__ import annotations

from pydantic import BaseModel, field_validator
from typing import Optional


class TelemetryPacket(BaseModel):
    """Validated representation of one Arduino JSON emission."""

    machine:     str
    state:       str
    fault:       str
    timestamp:   int
    valid:       bool = True
    temperature: Optional[float] = None
    rpm:         Optional[float] = None
    current:     Optional[float] = None
    vibration:   Optional[float] = None
    pressure:    Optional[float] = None

    @field_validator("machine")
    @classmethod
    def machine_must_be_known(cls, v: str) -> str:
        allowed = {"LATHE", "CONVEYOR", "PUMP", "AIR_COMPRESSOR"}
        if v.upper() not in allowed:
            raise ValueError(f"Unknown machine: {v!r}. Allowed: {allowed}")
        return v.upper()

    @field_validator("state")
    @classmethod
    def state_must_be_known(cls, v: str) -> str:
        allowed = {"BOOT", "IDLE", "STARTING", "RUNNING", "STOPPING", "FAULT"}
        if v.upper() not in allowed:
            raise ValueError(f"Unknown state: {v!r}. Allowed: {allowed}")
        return v.upper()

    @field_validator("fault")
    @classmethod
    def fault_must_be_known(cls, v: str) -> str:
        allowed = {
            "HEALTHY", "BEARING_WEAR", "MOTOR_OVERLOAD", "COOLING_FAILURE",
            "LOOSE_BELT", "SENSOR_FAILURE", "EMERGENCY_STOP", "POWER_LOSS",
        }
        if v.upper() not in allowed:
            raise ValueError(f"Unknown fault: {v!r}. Allowed: {allowed}")
        return v.upper()


class TelemetryResponse(BaseModel):
    """API outbound telemetry row."""

    id:          int
    received_at: str
    machine:     str
    state:       str
    fault:       str
    temperature: Optional[float]
    rpm:         Optional[float]
    current:     Optional[float]
    vibration:   Optional[float]
    pressure:    Optional[float]
    valid:       bool
    tick:        int
