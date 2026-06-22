"""Async helpers shared across services."""

from __future__ import annotations

import asyncio


async def pause(seconds: float) -> None:
    """Non-blocking wait compatible with FastMCP's running event loop."""
    await asyncio.sleep(seconds)
