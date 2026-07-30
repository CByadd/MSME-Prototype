"""Application configuration loaded from environment variables."""
from __future__ import annotations
import os


class Config:
    """All runtime configuration in one place. Override via environment variables."""

    SERIAL_PORT:     str  = os.getenv("SERIAL_PORT", "COM3")
    BAUD_RATE:       int  = int(os.getenv("BAUD_RATE", "9600"))
    DB_PATH:         str  = os.getenv("DB_PATH", "retrosense.db")
    USE_MOCK_SERIAL: bool = os.getenv("USE_MOCK_SERIAL", "true").lower() == "true"
    CORS_ORIGIN:     str  = os.getenv("CORS_ORIGIN", "http://localhost:5173")
    HOST:            str  = os.getenv("HOST", "0.0.0.0")
    PORT:            int  = int(os.getenv("PORT", "8000"))
