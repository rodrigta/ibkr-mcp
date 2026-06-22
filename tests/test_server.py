"""Regression tests for MCP tool parameter shadowing."""

import inspect

from ibkr_mcp import server


def test_account_tools_do_not_shadow_service_module():
    """Tool param 'account_id' must not shadow the account service import."""
    for name in ("ibkr_get_positions", "ibkr_get_account_summary", "ibkr_get_daytrade_status"):
        fn = getattr(server, name)
        source = inspect.getsource(fn)
        assert "account_service." in source
        assert "account.get_" not in source
