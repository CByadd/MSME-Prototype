"""Pydantic schema for alert API responses."""
from __future__ import annotations

from typing import Literal
from pydantic import BaseModel


class AlertResponse(BaseModel):
    """API outbound alert record."""

    id:           int
    created_at:   str
    machine:      str
    severity:     Literal["INFO", "WARNING", "CRITICAL"]
    description:  str
    acknowledged: bool
