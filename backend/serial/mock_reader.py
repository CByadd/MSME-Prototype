"""
MockSerialReader — generates synthetic telemetry packets for development.

Behaviour mirrors the Arduino firmware exactly:
  - Gradual state transitions: BOOT → IDLE → STARTING → RUNNING
  - Per-fault sensor drift accumulates each tick
  - LOOSE_BELT produces sinusoidal RPM fluctuation
  - SENSOR_FAILURE returns invalid=False with null readings
  - EMERGENCY_STOP and POWER_LOSS transition to FAULT state immediately

Drop-in replacement for SerialReader. No hardware required.
"""
from __future__ import annotations

import asyncio
import logging
import math
import random
import time
from typing import Callable, Awaitable

logger = logging.getLogger(__name__)

_BASE_PROFILES: dict[str, dict] = {
    "LATHE":          {"temperature": 42.0, "rpm": 1450.0, "current": 5.2, "vibration": 0.15, "pressure": 1.4},
    "CONVEYOR":       {"temperature": 35.0, "rpm":  120.0, "current": 3.8, "vibration": 0.22, "pressure": 0.8},
    "PUMP":           {"temperature": 38.0, "rpm": 1800.0, "current": 6.1, "vibration": 0.18, "pressure": 3.2},
    "AIR_COMPRESSOR": {"temperature": 50.0, "rpm": 1200.0, "current": 7.5, "vibration": 0.25, "pressure": 6.5},
}

_FAULT_DRIFTS: dict[str, dict] = {
    "BEARING_WEAR":    {"temperature": 0.05, "rpm": -0.5,  "current":  0.02, "vibration":  0.010, "pressure": -0.01},
    "MOTOR_OVERLOAD":  {"temperature": 0.08, "rpm":  0.0,  "current":  0.10, "vibration":  0.005, "pressure":  0.00},
    "COOLING_FAILURE": {"temperature": 0.15, "rpm":  0.0,  "current":  0.02, "vibration":  0.000, "pressure":  0.00},
    "LOOSE_BELT":      {"temperature": 0.01, "rpm": -2.0,  "current":  0.01, "vibration":  0.020, "pressure":  0.00},
}

_STATE_SEQUENCE = ["BOOT", "IDLE", "STARTING", "RUNNING"]
_STATE_DURATIONS = {"BOOT": 2, "IDLE": 3, "STARTING": 4, "RUNNING": 99999}
_STATE_RPM_MULT  = {"BOOT": 0.0, "IDLE": 0.0, "STARTING": 0.6, "RUNNING": 1.0, "STOPPING": 0.3, "FAULT": 0.0}
_STATE_TEMP_MULT = {"BOOT": 0.90, "IDLE": 0.92, "STARTING": 0.95, "RUNNING": 1.0, "STOPPING": 0.97, "FAULT": 1.10}
_STATE_CURR_MULT = {"BOOT": 0.10, "IDLE": 0.20, "STARTING": 0.70, "RUNNING": 1.0, "STOPPING": 0.50, "FAULT": 0.30}


class MockSerialReader:
    """Development-mode drop-in for SerialReader. Requires no hardware."""

    def __init__(self, interval_s: float = 1.0) -> None:
        self._interval   = interval_s
        self._running    = False
        self._callbacks: list[Callable[[dict], Awaitable[None]]] = []
        self._tick       = 0
        self._state_tick = 0

        self._machine = "LATHE"
        self._state   = "BOOT"
        self._fault   = "HEALTHY"
        self._base    = dict(_BASE_PROFILES["LATHE"])
        self._drift   = {k: 0.0 for k in ("temperature", "rpm", "current", "vibration", "pressure")}

    # ------------------------------------------------------------------
    # Public command API (mirrors Arduino serial commands)
    # ------------------------------------------------------------------

    def set_machine(self, machine: str) -> None:
        if machine in _BASE_PROFILES:
            self._machine = machine
            self._base    = dict(_BASE_PROFILES[machine])
            self._drift   = {k: 0.0 for k in self._drift}
            self._fault   = "HEALTHY"
            self._state   = "IDLE"
            self._state_tick = 0

    def set_fault(self, fault: str) -> None:
        self._fault = fault
        if fault in ("EMERGENCY_STOP", "POWER_LOSS"):
            self._state = "FAULT"

    def reset_fault(self) -> None:
        self._fault = "HEALTHY"
        self._drift = {k: 0.0 for k in self._drift}
        if self._state == "FAULT":
            self._state = "IDLE"
            self._state_tick = 0

    # ------------------------------------------------------------------
    # SerialReader interface
    # ------------------------------------------------------------------

    def on_packet(self, callback: Callable[[dict], Awaitable[None]]) -> None:
        self._callbacks.append(callback)

    async def start(self) -> None:
        self._running = True
        asyncio.ensure_future(self._loop())
        logger.info("MockSerialReader started (machine=%s)", self._machine)

    async def stop(self) -> None:
        self._running = False

    # ------------------------------------------------------------------
    # Internal loop
    # ------------------------------------------------------------------

    async def _loop(self) -> None:
        while self._running:
            self._state_tick += 1
            self._advance_state()
            self._apply_drift()
            packet = self._build_packet()
            for cb in self._callbacks:
                await cb(packet)
            self._tick += 1
            await asyncio.sleep(self._interval)

    def _advance_state(self) -> None:
        if self._fault in ("EMERGENCY_STOP", "POWER_LOSS"):
            self._state = "FAULT"
            return
        if self._state in ("RUNNING", "FAULT"):
            return
        duration = _STATE_DURATIONS.get(self._state, 99999)
        if self._state_tick >= duration and self._state in _STATE_SEQUENCE:
            idx = _STATE_SEQUENCE.index(self._state)
            if idx + 1 < len(_STATE_SEQUENCE):
                self._state = _STATE_SEQUENCE[idx + 1]
                self._state_tick = 0

    def _apply_drift(self) -> None:
        if self._fault in _FAULT_DRIFTS:
            for k, v in _FAULT_DRIFTS[self._fault].items():
                self._drift[k] = min(self._drift[k] + v, 60.0)

    def _build_packet(self) -> dict:
        if self._fault == "SENSOR_FAILURE":
            return {
                "machine": self._machine, "state": self._state,
                "fault": self._fault, "timestamp": self._tick,
                "valid": False,
                "temperature": None, "rpm": None, "current": None,
                "vibration": None, "pressure": None,
            }

        rpm_fluct = (
            30.0 * math.sin(time.monotonic() / 0.8)
            if self._fault == "LOOSE_BELT" else 0.0
        )

        def g(sigma: float) -> float:
            return random.gauss(0, sigma)

        s = self._state
        return {
            "machine":     self._machine,
            "state":       s,
            "fault":       self._fault,
            "timestamp":   self._tick,
            "valid":       True,
            "temperature": round(self._base["temperature"] * _STATE_TEMP_MULT.get(s, 1.0) + self._drift["temperature"] + g(0.3), 1),
            "rpm":         round(max(0.0, self._base["rpm"] * _STATE_RPM_MULT.get(s, 1.0) + self._drift["rpm"] + rpm_fluct + g(5.0)), 0),
            "current":     round(max(0.0, self._base["current"] * _STATE_CURR_MULT.get(s, 1.0) + self._drift["current"] + g(0.05)), 2),
            "vibration":   round(max(0.0, self._base["vibration"] + self._drift["vibration"] + g(0.005)), 3),
            "pressure":    round(max(0.0, self._base["pressure"] + self._drift["pressure"] + g(0.02)), 2),
        }
