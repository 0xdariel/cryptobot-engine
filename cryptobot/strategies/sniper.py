"""New token sniper — detect and buy tokens early based on liquidity and safety filters."""

from __future__ import annotations

import logging
from typing import Any

from cryptobot.strategies.base import BaseStrategy

logger = logging.getLogger(__name__)


class SniperStrategy(BaseStrategy):
    """Snipe newly listed tokens with configurable safety filters.

    Monitors for new liquidity pool creation events and evaluates:
    - Minimum liquidity threshold
    - Holder count
    - Buy/sell tax percentages
    - Contract verification status

    Automatically sets take-profit at configurable multiplier.
    """

    name = "sniper"

    def __init__(self, config: dict, engine: Any = None):
        super().__init__(config, engine)
        self.min_liquidity = config.get("min_liquidity_eth", 5.0)
        self.max_buy_amount = config.get("max_buy_amount_eth", 0.1)
        self.sell_multiplier = config.get("auto_sell_multiplier", 2.0)
        self.filters = config.get("filters", {})
        self._sniped_tokens: set[str] = set()

    def evaluate(self, prices: dict[str, float]) -> list[dict]:
        """Check for new token opportunities.

        In production this would listen to on-chain events. Here we
        implement the signal generation logic that can be backtested.
        """
        signals: list[dict] = []

        # Placeholder: in real implementation, query new pairs from DEX subgraphs
        # For backtesting, this receives token data as price entries
        for symbol, price in prices.items():
            if symbol in self._sniped_tokens:
                continue

            token_data = prices.get(f"{symbol}_meta", {})
            if not isinstance(token_data, dict):
                continue

            liquidity = token_data.get("liquidity", 0)
            holders = token_data.get("holders", 0)
            buy_tax = token_data.get("buy_tax", 0)
            sell_tax = token_data.get("sell_tax", 0)

            if liquidity < self.min_liquidity:
                continue
            if holders < self.filters.get("min_holders", 0):
                continue
            if buy_tax > self.filters.get("max_buy_tax", 100):
                continue
            if sell_tax > self.filters.get("max_sell_tax", 100):
                continue

            quantity = self.max_buy_amount / price if price > 0 else 0
            if quantity <= 0:
                continue

            self._sniped_tokens.add(symbol)
            signals.append({
                "strategy": self.name,
                "symbol": symbol,
                "side": "BUY",
                "quantity": quantity,
                "stop_loss": price * 0.5,  # 50% stop loss for snipes
                "take_profit": price * self.sell_multiplier,
                "reason": f"New token | liq={liquidity:.1f} ETH | holders={holders}",
            })

        return signals
