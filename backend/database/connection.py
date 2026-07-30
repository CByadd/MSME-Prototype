"""
Manages the aiosqlite database connection lifecycle.

Usage:
    db_conn = DatabaseConnection("retrosense.db")
    async with db_conn.get_db() as db:
        await db.execute(...)
"""
from __future__ import annotations

import aiosqlite
from contextlib import asynccontextmanager
from typing import AsyncGenerator


class DatabaseConnection:
    """Wraps an aiosqlite database path and provides a context-managed connection."""

    def __init__(self, db_path: str = "retrosense.db") -> None:
        self._db_path = db_path

    @asynccontextmanager
    async def get_db(self) -> AsyncGenerator[aiosqlite.Connection, None]:
        """Yield a live aiosqlite connection with WAL mode and Row factory configured."""
        async with aiosqlite.connect(self._db_path) as db:
            db.row_factory = aiosqlite.Row
            await db.execute("PRAGMA journal_mode=WAL;")
            await db.execute("PRAGMA synchronous=NORMAL;")
            yield db
