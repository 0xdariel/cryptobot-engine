"""Strategies package — registry of available trading strategies."""

from __future__ import annotations

from cryptobot.strategies.base import BaseStrategy
from cryptobot.strategies.sniper import SniperStrategy
from cryptobot.strategies.grid import GridStrategy
from cryptobot.strategies.dca import DCAStrategy
from cryptobot.strategies.arbitrage import ArbitrageStrategy

STRATEGY_REGISTRY: dict[str, type[BaseStrategy]] = {
    "sniper": SniperStrategy,
    "grid": GridStrategy,
    "dca": DCAStrategy,
    "arbitrage": ArbitrageStrategy,
}

__all__ = [
    "BaseStrategy",
    "SniperStrategy",
    "GridStrategy",
    "DCAStrategy",
    "ArbitrageStrategy",
    "STRATEGY_REGISTRY",
]
