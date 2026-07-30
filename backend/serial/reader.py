"""
SerialReader — asynchronously reads newline-delimited JSON from a UART serial port.

This class has no knowledge of machine logic, databases, or networking.
It reads bytes, decodes JSON, and fires registered async callbacks.

To use with real industrial hardware, only the port path and baud rate need
to change — all processing logic remains in the pipeline layer.
"""
from __future__ import annotations

import asyncio
import json
import logging
from typing import Callable, Awaitable

logger = logging.getLogger(__name__)

# serial_asyncio is only available when pyserial-asyncio is installed.
# Import is deferred to start() so the module can be imported on dev machines
# without a serial port attached.


class SerialReader:
    """Reads newline-terminated JSON packets from a serial port asynchronously."""

    def __init__(self, port: str, baud_rate: int = 9600) -> None:
        self._port      = port
        self._baud_rate = baud_rate
        self._callbacks: list[Callable[[dict], Awaitable[None]]] = []
        self._transport = None

    def on_packet(self, callback: Callable[[dict], Awaitable[None]]) -> None:
        """Register an async callback invoked for every valid JSON packet received."""
        self._callbacks.append(callback)

    async def start(self) -> None:
        """Open the serial port and begin the async read loop."""
        import serial_asyncio  # deferred import

        loop = asyncio.get_event_loop()
        try:
            self._transport, _ = await serial_asyncio.create_serial_connection(
                loop,
                lambda: _LineProtocol(self._dispatch),
                self._port,
                baudrate=self._baud_rate,
            )
            logger.info("SerialReader connected: %s @ %d baud", self._port, self._baud_rate)
        except Exception as exc:
            logger.error("Serial port open failed (%s): %s", self._port, exc)
            raise

    async def stop(self) -> None:
        """Close the serial connection."""
        if self._transport:
            self._transport.close()
            self._transport = None

    async def _dispatch(self, raw: dict) -> None:
        for cb in self._callbacks:
            await cb(raw)


class _LineProtocol(asyncio.Protocol):
    """asyncio Protocol that accumulates bytes and fires on each newline."""

    def __init__(self, dispatch: Callable[[dict], Awaitable[None]]) -> None:
        self._dispatch = dispatch
        self._buffer   = b""

    def data_received(self, data: bytes) -> None:
        self._buffer += data
        while b"\n" in self._buffer:
            line, self._buffer = self._buffer.split(b"\n", 1)
            line = line.strip()
            if not line:
                continue
            try:
                packet = json.loads(line.decode("utf-8", errors="replace"))
                asyncio.ensure_future(self._dispatch(packet))
            except json.JSONDecodeError:
                logger.warning("Invalid JSON from serial: %r", line[:120])
