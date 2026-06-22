"""IBKR MCP server entrypoint."""

from __future__ import annotations

import sys
from typing import Literal

from mcp.server.fastmcp import FastMCP

from .config import is_trading_allowed, settings
from .connection import configure_logging
from .services import account as account_service
from .services import market as market_service
from .services import orders as orders_service

INSTRUCTIONS = """IBKR MCP — Interactive Brokers via IB Gateway.

MODE RULES:
- Live server (port 4001): READ-ONLY. Positions, quotes, option chains, day-trade status.
- Paper server (port 4002): Same reads PLUS place/cancel stock and option orders.

TOOL GUIDE:
- ibkr_health_check → verify Gateway connection (call first)
- ibkr_get_positions → current portfolio positions
- ibkr_get_account_summary → full account values
- ibkr_get_daytrade_status → day-trade balance and PDT-related tags
- ibkr_get_quote → live snapshot quote for stock or option
- ibkr_get_historical_bars → OHLCV bars for a stock
- ibkr_get_option_chain → expirations and strikes for an underlying
- ibkr_place_stock_order / ibkr_place_option_order → paper only
- ibkr_cancel_order → paper only
- ibkr_get_open_orders → list open orders
"""

mcp = FastMCP("ibkr", instructions=INSTRUCTIONS)


@mcp.tool()
async def ibkr_health_check() -> dict:
    """Check IB Gateway connection and account mode."""
    return await account_service.health_check()


@mcp.tool()
async def ibkr_get_positions(account_id: str | None = None) -> list:
    """Get current portfolio positions."""
    return await account_service.get_positions(account=account_id)


@mcp.tool()
async def ibkr_get_account_summary(account_id: str | None = None) -> list:
    """Get account summary values (buying power, net liquidation, etc.)."""
    return await account_service.get_account_summary(account=account_id)


@mcp.tool()
async def ibkr_get_daytrade_status(account_id: str | None = None) -> dict:
    """Get day-trade balance and PDT-related account tags."""
    return await account_service.get_daytrade_status(account=account_id)


@mcp.tool()
async def ibkr_get_quote(
    symbol: str,
    sec_type: Literal["STK", "OPT"] = "STK",
    exchange: str = "SMART",
    currency: str = "USD",
    expiry: str | None = None,
    strike: float | None = None,
    right: Literal["C", "P"] | None = None,
) -> dict:
    """Get a market data snapshot. For options, pass expiry (YYYYMMDD), strike, and right."""
    return await market_service.get_quote(
        symbol,
        sec_type=sec_type,
        exchange=exchange,
        currency=currency,
        expiry=expiry,
        strike=strike,
        right=right,
    )


@mcp.tool()
async def ibkr_get_historical_bars(
    symbol: str,
    duration: str = "1 D",
    bar_size: str = "5 mins",
    what_to_show: str = "TRADES",
    use_rth: bool = True,
    exchange: str = "SMART",
    currency: str = "USD",
) -> dict:
    """Get historical OHLCV bars for a stock."""
    return await market_service.get_historical_bars(
        symbol,
        duration=duration,
        bar_size=bar_size,
        what_to_show=what_to_show,
        use_rth=use_rth,
        exchange=exchange,
        currency=currency,
    )


@mcp.tool()
async def ibkr_get_option_chain(
    symbol: str,
    exchange: str = "SMART",
    currency: str = "USD",
) -> dict:
    """Get option chain expirations and strikes for an underlying symbol."""
    return await market_service.get_option_chain(symbol, exchange=exchange, currency=currency)


@mcp.tool()
async def ibkr_place_stock_order(
    symbol: str,
    action: Literal["BUY", "SELL"],
    quantity: float,
    order_type: Literal["MKT", "LMT"] = "MKT",
    limit_price: float | None = None,
    exchange: str = "SMART",
    currency: str = "USD",
    account_id: str | None = None,
) -> dict:
    """Place a stock order. Paper account only."""
    return await orders_service.place_stock_order(
        symbol,
        action,
        quantity,
        order_type=order_type,
        limit_price=limit_price,
        exchange=exchange,
        currency=currency,
        account=account_id,
    )


@mcp.tool()
async def ibkr_place_option_order(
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
    account_id: str | None = None,
) -> dict:
    """Place a single-leg option order. Paper account only."""
    return await orders_service.place_option_order(
        symbol,
        expiry,
        strike,
        right,
        action,
        quantity,
        order_type=order_type,
        limit_price=limit_price,
        exchange=exchange,
        currency=currency,
        account=account_id,
    )


@mcp.tool()
async def ibkr_cancel_order(order_id: int) -> dict:
    """Cancel an open order. Paper account only."""
    return await orders_service.cancel_order(order_id)


@mcp.tool()
async def ibkr_get_open_orders() -> list:
    """List open orders."""
    return await orders_service.get_open_orders()


def main() -> None:
    configure_logging()
    mode = settings.mode
    trading = "enabled" if is_trading_allowed() else "disabled"
    print(
        f"ibkr-mcp | mode={mode} port={settings.port} trading={trading}",
        file=sys.stderr,
    )
    print(
        "Unofficial IBKR tool — not affiliated with Interactive Brokers.",
        file=sys.stderr,
    )
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
