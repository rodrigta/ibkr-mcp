"""Market data services."""

from __future__ import annotations

from typing import Any, Literal

from ib_async import IB, Option, Stock

from ..async_util import pause
from ..config import Settings, settings
from ..connection import get_ib


def _ticker_dict(ticker: Any) -> dict[str, Any]:
    return {
        "bid": ticker.bid,
        "ask": ticker.ask,
        "last": ticker.last,
        "close": ticker.close,
        "open": ticker.open,
        "high": ticker.high,
        "low": ticker.low,
        "volume": ticker.volume,
        "marketPrice": ticker.marketPrice(),
    }


async def get_quote(
    symbol: str,
    sec_type: Literal["STK", "OPT"] = "STK",
    exchange: str = "SMART",
    currency: str = "USD",
    *,
    expiry: str | None = None,
    strike: float | None = None,
    right: Literal["C", "P"] | None = None,
    cfg: Settings | None = None,
) -> dict[str, Any]:
    cfg = cfg or settings
    ib = await get_ib(cfg)
    contract = _build_contract(
        symbol, sec_type, exchange, currency, expiry=expiry, strike=strike, right=right
    )
    qualified = await ib.qualifyContractsAsync(contract)
    if not qualified:
        raise RuntimeError(f"Could not qualify contract for {symbol}")

    ticker = ib.reqMktData(contract, "", False, False)
    for _ in range(30):
        price = ticker.marketPrice()
        if price == price and price > 0:  # NaN check
            break
        if ticker.last and ticker.last > 0:
            break
        if ticker.bid and ticker.ask and ticker.bid > 0:
            break
        await pause(0.1)
    result = _ticker_dict(ticker)
    ib.cancelMktData(contract)
    return {
        "symbol": symbol,
        "secType": sec_type,
        "contract": {
            "symbol": contract.symbol,
            "secType": contract.secType,
            "exchange": contract.exchange,
            "currency": contract.currency,
            "localSymbol": getattr(contract, "localSymbol", None),
        },
        "quote": result,
    }


async def get_historical_bars(
    symbol: str,
    duration: str = "1 D",
    bar_size: str = "5 mins",
    what_to_show: str = "TRADES",
    use_rth: bool = True,
    exchange: str = "SMART",
    currency: str = "USD",
    cfg: Settings | None = None,
) -> dict[str, Any]:
    cfg = cfg or settings
    ib = await get_ib(cfg)
    contract = Stock(symbol, exchange, currency)
    qualified = await ib.qualifyContractsAsync(contract)
    if not qualified:
        raise RuntimeError(f"Could not qualify stock contract for {symbol}")

    bars = await ib.reqHistoricalDataAsync(
        contract,
        endDateTime="",
        durationStr=duration,
        barSizeSetting=bar_size,
        whatToShow=what_to_show,
        useRTH=use_rth,
    )
    return {
        "symbol": symbol,
        "count": len(bars),
        "bars": [
            {
                "date": str(bar.date),
                "open": bar.open,
                "high": bar.high,
                "low": bar.low,
                "close": bar.close,
                "volume": bar.volume,
            }
            for bar in bars
        ],
    }


async def get_option_chain(
    symbol: str,
    exchange: str = "SMART",
    currency: str = "USD",
    cfg: Settings | None = None,
) -> dict[str, Any]:
    cfg = cfg or settings
    ib = await get_ib(cfg)
    stock = Stock(symbol, exchange, currency)
    qualified = await ib.qualifyContractsAsync(stock)
    if not qualified:
        raise RuntimeError(f"Could not qualify underlying {symbol}")

    chains = await ib.reqSecDefOptParamsAsync(
        stock.symbol, "", stock.secType, stock.conId
    )
    return {
        "symbol": symbol,
        "underlyingConId": stock.conId,
        "chains": [
            {
                "exchange": chain.exchange,
                "tradingClass": chain.tradingClass,
                "multiplier": chain.multiplier,
                "expirations": list(chain.expirations),
                "strikes": list(chain.strikes),
            }
            for chain in chains
        ],
    }


def _build_contract(
    symbol: str,
    sec_type: str,
    exchange: str,
    currency: str,
    *,
    expiry: str | None,
    strike: float | None,
    right: str | None,
) -> Stock | Option:
    if sec_type == "STK":
        return Stock(symbol, exchange, currency)
    if sec_type == "OPT":
        if not expiry or strike is None or not right:
            raise ValueError("Options require expiry, strike, and right (C or P).")
        return Option(symbol, expiry, strike, right, exchange, currency=currency)
    raise ValueError(f"Unsupported secType: {sec_type}")
