"""Pydantic schema for dashboard → backend commands."""
from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel


class CommandRequest(BaseModel):
    """Validated inbound command from the React dashboard."""

    cmd: Literal["SET_MACHINE", "SET_FAULT", "RESET_FAULT"]
    machine: Optional[Literal["LATHE", "CONVEYOR", "PUMP", "AIR_COMPRESSOR"]] = None
    fault: Optional[Literal[
        "HEALTHY", "BEARING_WEAR", "MOTOR_OVERLOAD", "COOLING_FAILURE",
        "LOOSE_BELT", "SENSOR_FAILURE", "EMERGENCY_STOP", "POWER_LOSS",
    ]] = None
