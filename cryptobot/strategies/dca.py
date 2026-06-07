"""Dollar-Cost Averaging strategy."""

from __future__ import annotations

import time
import logging
from typing import Any

from cryptobot.strategies.base import BaseStrategy

logger = logging.getLogger(__name__)


class DCAStrategy(BaseStrategy):
    """Dollar-Cost Averaging: buy fixed USD amounts at regular intervals.

    Optionally doubles the buy amount when price drops significantly
    from the last buy price (value averaging enhancement).
    """

    name = "dca"

    def __init__(self, config: dict, engine: Any = None):
        super().__init__(config, engine)
        self.symbol = config.get("symbol", "ETH/USDC")
        self.buy_amount = config.get("buy_amount", 100)
        self.interval_hours = config.get("interval_hours", 24)
        self.drop_extra_pct = config.get("price_drop_extra_buy_pct", 10)
        self._last_buy_time: float = 0
        self._last_buy_price: float = 0

    def evaluate(self, prices: dict[str, float]) -> list[dict]:
        """Buy at fixed intervals; optionally double down on dips."""
        signals: list[dict] = []
        price = prices.get(self.symbol, 0)
        if price <= 0:
            return signals

        now = time.time()
        interval_sec = self.interval_hours * 3600
        elapsed = now - self._last_buy_time if self._last_buy_time else interval_sec

        if elapsed < interval_sec:
            return signals

        amount = self.buy_amount

        # Value-averaging: buy extra on dips
        if self._last_buy_price > 0:
            drop_pct = ((self._last_buy_price - price) / self._last_buy_price) * 100
            if drop_pct >= self.drop_extra_pct:
                amount *= 2
                logger.info("DCA dip detected: %.1f%% drop → doubling buy", drop_pct)

        qty = amount / price
        signals.append({
            "strategy": self.name,
            "symbol": self.symbol,
            "side": "BUY",
            "quantity": qty,
            "stop_loss": None,
            "take_profit": price * 1.5,  # 50% TP on accumulated
            "reason": f"DCA buy ${amount:.0f} @ {price:.2f}",
        })

        self._last_buy_time = now
        self._last_buy_price = price
        return signals
