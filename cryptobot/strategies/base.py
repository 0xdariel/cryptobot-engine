"""Abstract base class for all trading strategies."""

from __future__ import annotations

import abc
import logging
from typing import Any

logger = logging.getLogger(__name__)


class BaseStrategy(abc.ABC):
    """Every strategy must subclass this and implement evaluate()."""

    name: str = "base"

    def __init__(self, config: dict, engine: Any = None):
        self.config = config
        self.engine = engine
        self.enabled = config.get("enabled", False)

    @abc.abstractmethod
    def evaluate(self, prices: dict[str, float]) -> list[dict]:
        """Run strategy logic against current prices.

        Returns a list of signal dicts:
            {
                "strategy": str,
                "symbol": str,
                "side": "BUY" | "SELL",
                "quantity": float,
                "stop_loss": float | None,
                "take_profit": float | None,
                "reason": str,
            }
        """
        ...

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} name={self.name} enabled={self.enabled}>"
