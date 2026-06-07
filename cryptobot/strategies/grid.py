"""Grid trading strategy — place buy/sell orders at fixed price intervals."""

from __future__ import annotations

import logging
from typing import Any

from cryptobot.strategies.base import BaseStrategy

logger = logging.getLogger(__name__)


class GridStrategy(BaseStrategy):
    """Grid trading: automatically buy low and sell high within a range.

    Divides a price range into N grid levels. Places buy orders below
    the current price and sell orders above. Profits from oscillation.
    """

    name = "grid"

    def __init__(self, config: dict, engine: Any = None):
        super().__init__(config, engine)
        self.symbol = config.get("symbol", "ETH/USDC")
        self.lower = config.get("lower_price", 1800)
        self.upper = config.get("upper_price", 2200)
        self.grid_count = config.get("grid_count", 20)
        self.amount_per_grid = config.get("amount_per_grid", 50)
        self._grids: list[float] = []
        self._filled_grids: dict[float, str] = {}  # price -> side
        self._build_grids()

    def _build_grids(self):
        """Calculate grid price levels."""
        step = (self.upper - self.lower) / self.grid_count
        self._grids = [self.lower + i * step for i in range(self.grid_count + 1)]

    def evaluate(self, prices: dict[str, float]) -> list[dict]:
        """Generate signals when price crosses grid levels."""
        signals: list[dict] = []
        price = prices.get(self.symbol, 0)
        if price <= 0:
            return signals

        for grid_price in self._grids:
            prev_side = self._filled_grids.get(grid_price)

            # Price crossed below grid → BUY
            if price <= grid_price and prev_side != "BUY":
                qty = self.amount_per_grid / price
                signals.append({
                    "strategy": self.name,
                    "symbol": self.symbol,
                    "side": "BUY",
                    "quantity": qty,
                    "stop_loss": self.lower * 0.95,
                    "take_profit": None,
                    "reason": f"Grid buy @ {grid_price:.2f}",
                })
                self._filled_grids[grid_price] = "BUY"

            # Price crossed above grid → SELL
            elif price >= grid_price and prev_side == "BUY":
                qty = self.amount_per_grid / price
                signals.append({
                    "strategy": self.name,
                    "symbol": self.symbol,
                    "side": "SELL",
                    "quantity": qty,
                    "stop_loss": None,
                    "take_profit": None,
                    "reason": f"Grid sell @ {grid_price:.2f}",
                })
                self._filled_grids[grid_price] = "SELL"

        return signals
