"""Arbitrage strategy — find and exploit cross-DEX price differences."""

from .base import BaseStrategy, Signal


class ArbitrageStrategy(BaseStrategy):
    """Cross-DEX arbitrage strategy.

    Monitors price differences across DEXes and executes
    arbitrage when spread exceeds gas + slippage costs.
    """

    name = "arbitrage"

    def __init__(self, config: dict):
        super().__init__(config)
        self.min_spread = config.get("min_spread", 0.02)  # 2% minimum spread
        self.max_gas_cost = config.get("max_gas_cost", 0.01)  # Max 0.01 ETH gas
        self.pairs = config.get("pairs", [])
        self.dexes = config.get("dexes", ["uniswap", "sushiswap"])

    def analyze(self, market_data: dict) -> Signal | None:
        """Check for arbitrage opportunities across DEXes."""
        for pair in self.pairs:
            prices = {}
            for dex in self.dexes:
                price = market_data.get(f"{dex}:{pair}", 0)
                if price > 0:
                    prices[dex] = price

            if len(prices) < 2:
                continue

            min_dex = min(prices, key=prices.get)
            max_dex = max(prices, key=prices.get)
            spread = (prices[max_dex] - prices[min_dex]) / prices[min_dex]

            if spread > self.min_spread:
                return Signal(
                    action="buy",  # Buy on cheap DEX
                    pair=pair,
                    price=prices[min_dex],
                    amount=0,
                    confidence=min(spread / self.min_spread, 1.0),
                    reason=f"Arb opportunity: {spread:.2%} spread on {pair} ({min_dex} vs {max_dex})",
                )

        return None
