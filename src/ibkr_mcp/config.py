"""Environment-based configuration and trading guards."""

from __future__ import annotations

import os
from dataclasses import dataclass

PAPER_PORT = 4002
LIVE_PORT = 4001

DAYTRADE_TAGS = frozenset({
    "DayTradesRemaining",
    "DayTradingStatus-S",
    "BuyingPower",
    "AvailableFunds",
    "NetLiquidation",
    "ExcessLiquidity",
    "MaintMarginReq",
    "InitMarginReq",
})


def _env_bool(name: str, default: bool = False) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    host: str
    port: int
    client_id: int
    account: str | None
    trading_enabled: bool

    @property
    def is_paper(self) -> bool:
        return self.port == PAPER_PORT

    @property
    def is_live(self) -> bool:
        return self.port == LIVE_PORT

    @property
    def mode(self) -> str:
        if self.is_paper:
            return "paper"
        if self.is_live:
            return "live"
        return f"custom_port_{self.port}"


def load_settings(
    *,
    host: str | None = None,
    port: int | None = None,
    client_id: int | None = None,
    account: str | None = None,
    trading_enabled: bool | None = None,
) -> Settings:
    return Settings(
        host=host if host is not None else os.environ.get("IBKR_HOST", "localhost"),
        port=port if port is not None else int(os.environ.get("IBKR_PORT", str(PAPER_PORT))),
        client_id=client_id
        if client_id is not None
        else int(os.environ.get("IBKR_CLIENT_ID", "11")),
        account=account if account is not None else os.environ.get("IBKR_ACCOUNT") or None,
        trading_enabled=trading_enabled
        if trading_enabled is not None
        else _env_bool("IBKR_TRADING_ENABLED", default=False),
    )


settings = load_settings()


def is_trading_allowed(cfg: Settings | None = None) -> bool:
    cfg = cfg or settings
    return cfg.trading_enabled and cfg.port == PAPER_PORT


def trading_guard_error(cfg: Settings | None = None) -> str:
    cfg = cfg or settings
    if cfg.port != PAPER_PORT:
        return (
            f"Order placement is blocked on port {cfg.port}. "
            f"Use the paper launcher (port {PAPER_PORT}) to trade."
        )
    if not cfg.trading_enabled:
        return (
            "Order placement is disabled (IBKR_TRADING_ENABLED=false). "
            "Use ibkr-mcp-paper.cmd to enable trading."
        )
    return "Trading is not allowed."
