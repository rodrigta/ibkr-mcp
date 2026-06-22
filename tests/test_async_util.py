"""Tests for async sleep helper."""

from ibkr_mcp.async_util import pause


async def test_pause_does_not_raise_in_running_loop():
    await pause(0.01)
