"""Market data feeds."""

from __future__ import annotations
import requests


COINGECKO_URL = "https://api.coingecko.com/api/v3"


def get_price_coingecko(token_ids: list[str], vs: str = "usd") -> dict:
    """Get prices from CoinGecko."""
    ids = ",".join(token_ids)
    resp = requests.get(
        f"{COINGECKO_URL}/simple/price",
        params={"ids": ids, "vs_currencies": vs},
        timeout=10,
    )
    return resp.json()


def get_historical_prices(token_id: str, days: int = 30, vs: str = "usd") -> list[dict]:
    """Get historical price data for backtesting."""
    resp = requests.get(
        f"{COINGECKO_URL}/coins/{token_id}/market_chart",
        params={"vs_currency": vs, "days": days, "interval": "daily"},
        timeout=10,
    )
    data = resp.json()

    prices = []
    for ts, price in data.get("prices", []):
        prices.append({
            "timestamp": ts // 1000,
            "price": price,
        })

    return prices
