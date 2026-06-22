"""Order management services (paper account only)."""

from __future__ import annotations

from typing import Any, Literal

from ib_async import IB, LimitOrder, MarketOrder, Option, Stock

from ..async_util import pause
from ..config import Settings, is_trading_allowed, settings, trading_guard_error
from ..connection import get_ib, resolve_account


def _require_trading(cfg: Settings | None = None) -> Settings:
    cfg = cfg or settings
    if not is_trading_allowed(cfg):
        raise PermissionError(trading_guard_error(cfg))
    return cfg


def _order_dict(trade: Any) -> dict[str, Any]:
    order = trade.order
    contract = trade.contract
    return {
        "orderId": order.orderId,
        "status": trade.orderStatus.status,
        "action": order.action,
        "totalQuantity": order.totalQuantity,
        "orderType": order.orderType,
        "lmtPrice": getattr(order, "lmtPrice", None),
        "symbol": contract.symbol,
        "secType": contract.secType,
        "localSymbol": getattr(contract, "localSymbol", None),
    }


async def place_stock_order(
    symbol: str,
    action: Literal["BUY", "SELL"],
    quantity: float,
    order_type: Literal["MKT", "LMT"] = "MKT",
    limit_price: float | None = None,
    exchange: str = "SMART",
    currency: str = "USD",
    account: str | None = None,
    cfg: Settings | None = None,
) -> dict[str, Any]:
    cfg = _require_trading(cfg)
    ib = await get_ib(cfg)
    acct = resolve_account(ib, account or cfg.account)

    contract = Stock(symbol, exchange, currency)
    qualified = await ib.qualifyContractsAsync(contract)
    if not qualified:
        raise RuntimeError(f"Could not qualify stock contract for {symbol}")

    order = _build_order(action, quantity, order_type, limit_price)
    order.account = acct
    trade = ib.placeOrder(contract, order)
    await pause(1)
    return _order_dict(trade)


async def place_option_order(
    symbol: str,
    expiry: str,
    strike: float,
    right: Literal["C", "P"],
    action: Literal["BUY", "SELL"],
    quantity: float,
    order_type: Literal["MKT", "LMT"] = "MKT",
    limit_price: float | None = None,
    exchange: str = "SMART",
    currency: str = "USD",
    account: str | None = None,
    cfg: Settings | None = None,
) -> dict[str, Any]:
    cfg = _require_trading(cfg)
    ib = await get_ib(cfg)
    acct = resolve_account(ib, account or cfg.account)

    contract = Option(symbol, expiry, strike, right, exchange, currency=currency)
    qualified = await ib.qualifyContractsAsync(contract)
    if not qualified:
        raise RuntimeError(
            f"Could not qualify option {symbol} {expiry} {strike}{right}"
        )

    order = _build_order(action, quantity, order_type, limit_price)
    order.account = acct
    trade = ib.placeOrder(contract, order)
    await pause(1)
    return _order_dict(trade)


async def cancel_order(order_id: int, cfg: Settings | None = None) -> dict[str, Any]:
    cfg = _require_trading(cfg)
    ib = await get_ib(cfg)
    open_trades = ib.openTrades()
    trade = next((t for t in open_trades if t.order.orderId == order_id), None)
    if trade is None:
        raise RuntimeError(f"Open order {order_id} not found.")
    ib.cancelOrder(trade.order)
    await pause(1)
    return {"cancelled": True, "orderId": order_id, "status": trade.orderStatus.status}


async def get_open_orders(cfg: Settings | None = None) -> list[dict[str, Any]]:
    cfg = cfg or settings
    ib = await get_ib(cfg)
    return [_order_dict(trade) for trade in ib.openTrades()]


def _build_order(
    action: str,
    quantity: float,
    order_type: str,
    limit_price: float | None,
) -> MarketOrder | LimitOrder:
    if order_type == "MKT":
        return MarketOrder(action, quantity)
    if order_type == "LMT":
        if limit_price is None:
            raise ValueError("limit_price is required for LMT orders.")
        return LimitOrder(action, quantity, limit_price)
    raise ValueError(f"Unsupported order_type: {order_type}")
