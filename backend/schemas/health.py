"""Pydantic schemas for health engine results."""
from __future__ import annotations

from pydantic import BaseModel


class HealthResult(BaseModel):
    """Output of the HealthEngine — carries score and penalty breakdown."""

    score:     float                  # 0–100
    machine:   str
    penalties: dict[str, float]       # e.g. {"high_temperature": 12.5}


class HealthResponse(BaseModel):
    """API outbound health history row."""

    id:          int
    recorded_at: str
    machine:     str
    score:       float
    penalties:   str  # JSON string as stored in DB
