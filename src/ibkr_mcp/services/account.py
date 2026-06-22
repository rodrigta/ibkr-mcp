"""Account and portfolio services."""

from __future__ import annotations

from typing import Any

from ib_async import IB

from ..config import DAYTRADE_TAGS, Settings, settings
from ..connection import get_ib, resolve_account


def _contract_dict(contract: Any) -> dict[str, Any]:
    return {
        "symbol": contract.symbol,
        "secType": contract.secType,
        "exchange": contract.exchange,
        "currency": contract.currency,
        "localSymbol": getattr(contract, "localSymbol", None),
        "strike": getattr(contract, "strike", None),
        "right": getattr(contract, "right", None),
        "lastTradeDateOrContractMonth": getattr(contract, "lastTradeDateOrContractMonth", None),
    }


async def health_check(cfg: Settings | None = None) -> dict[str, Any]:
    cfg = cfg or settings
    try:
        ib = await get_ib(cfg)
        account = resolve_account(ib, cfg.account)
        return {
            "success": True,
            "connected": ib.isConnected(),
            "host": cfg.host,
            "port": cfg.port,
            "mode": cfg.mode,
            "trading_enabled": cfg.trading_enabled,
            "account": account,
            "managed_accounts": list(ib.managedAccounts()),
        }
    except Exception as exc:
        return {
            "success": False,
            "connected": False,
            "host": cfg.host,
            "port": cfg.port,
            "mode": cfg.mode,
            "error": str(exc),
            "hint": (
                "Ensure IB Gateway is running, API is enabled, and "
                "host.docker.internal is reachable from the container."
            ),
        }


async def get_positions(account: str | None = None, cfg: Settings | None = None) -> list[dict[str, Any]]:
    cfg = cfg or settings
    ib = await get_ib(cfg)
    acct = resolve_account(ib, account or cfg.account)
    positions = ib.positions(acct)
    return [
        {
            "account": pos.account,
            "position": pos.position,
            "avgCost": pos.avgCost,
            "contract": _contract_dict(pos.contract),
        }
        for pos in positions
    ]


async def get_account_summary(account: str | None = None, cfg: Settings | None = None) -> list[dict[str, Any]]:
    cfg = cfg or settings
    ib = await get_ib(cfg)
    acct = resolve_account(ib, account or cfg.account)
    summary = await ib.accountSummaryAsync(acct)
    return [
        {
            "account": item.account,
            "tag": item.tag,
            "value": item.value,
            "currency": item.currency,
        }
        for item in summary
    ]


async def get_daytrade_status(account: str | None = None, cfg: Settings | None = None) -> dict[str, Any]:
    cfg = cfg or settings
    ib = await get_ib(cfg)
    acct = resolve_account(ib, account or cfg.account)
    summary = await ib.accountSummaryAsync(acct)
    tags = {item.tag: {"value": item.value, "currency": item.currency} for item in summary}
    daytrade = {tag: tags[tag] for tag in DAYTRADE_TAGS if tag in tags}
    return {
        "account": acct,
        "mode": cfg.mode,
        "daytrade": daytrade,
    }
