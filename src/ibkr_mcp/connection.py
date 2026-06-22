"""Singleton ib_async connection manager."""

from __future__ import annotations

import asyncio
import logging
import sys

from ib_async import IB

from .config import Settings, settings

logger = logging.getLogger(__name__)

_ib: IB | None = None
_connect_lock = asyncio.Lock()


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s ibkr-mcp | %(message)s",
        stream=sys.stderr,
    )


async def get_ib(cfg: Settings | None = None) -> IB:
    """Return a connected IB instance, reconnecting if needed."""
    global _ib
    cfg = cfg or settings

    async with _connect_lock:
        if _ib is not None and _ib.isConnected():
            return _ib

        if _ib is not None:
            try:
                _ib.disconnect()
            except Exception:
                pass

        ib = IB()
        logger.info(
            "Connecting to IB Gateway at %s:%s (clientId=%s, mode=%s)",
            cfg.host,
            cfg.port,
            cfg.client_id,
            cfg.mode,
        )
        await ib.connectAsync(cfg.host, cfg.port, clientId=cfg.client_id, timeout=15)
        await ib.reqPositionsAsync()
        await ib.reqAccountSummaryAsync()
        _ib = ib
        return _ib


async def disconnect_ib() -> None:
    global _ib
    if _ib is not None and _ib.isConnected():
        _ib.disconnect()
    _ib = None


def resolve_account(ib: IB, account: str | None = None) -> str:
    accounts = ib.managedAccounts()
    if not accounts:
        raise RuntimeError("No managed accounts returned from IB Gateway.")
    if account:
        if account not in accounts:
            raise RuntimeError(
                f"Account {account!r} not found. Available: {', '.join(accounts)}"
            )
        return account
    if len(accounts) == 1:
        return accounts[0]
    preferred = settings.account
    if preferred and preferred in accounts:
        return preferred
    return accounts[0]
