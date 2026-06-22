"""Config and trading guard tests."""

from ibkr_mcp.config import (
    LIVE_PORT,
    PAPER_PORT,
    is_trading_allowed,
    load_settings,
    trading_guard_error,
)


def test_paper_trading_allowed_when_enabled():
    cfg = load_settings(port=PAPER_PORT, trading_enabled=True)
    assert is_trading_allowed(cfg) is True


def test_live_trading_blocked_even_when_flag_true():
    cfg = load_settings(port=LIVE_PORT, trading_enabled=True)
    assert is_trading_allowed(cfg) is False


def test_paper_trading_blocked_when_flag_false():
    cfg = load_settings(port=PAPER_PORT, trading_enabled=False)
    assert is_trading_allowed(cfg) is False


def test_trading_guard_error_live():
    cfg = load_settings(port=LIVE_PORT, trading_enabled=False)
    msg = trading_guard_error(cfg)
    assert str(LIVE_PORT) in msg


def test_mode_detection():
    paper = load_settings(port=PAPER_PORT)
    live = load_settings(port=LIVE_PORT)
    assert paper.mode == "paper"
    assert live.mode == "live"
