"""Backtesting engine."""

from __future__ import annotations
import logging
from dataclasses import dataclass, field

log = logging.getLogger("cryptobot.backtest")


@dataclass
class BacktestResult:
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    total_pnl: float = 0.0
    max_drawdown: float = 0.0
    win_rate: float = 0.0
    sharpe_ratio: float = 0.0
    trades: list = field(default_factory=list)

    def summary(self) -> str:
        return (
            f"📊 Backtest Results\n"
            f"{'='*40}\n"
            f"Total Trades:   {self.total_trades}\n"
            f"Win Rate:       {self.win_rate:.1%}\n"
            f"Total PnL:      {self.total_pnl:+.4f} ETH\n"
            f"Max Drawdown:   {self.max_drawdown:.2%}\n"
            f"Sharpe Ratio:   {self.sharpe_ratio:.2f}\n"
            f"Winners:        {self.winning_trades}\n"
            f"Losers:         {self.losing_trades}\n"
        )


def run_backtest(strategy, price_data: list[dict], initial_capital: float = 10.0) -> BacktestResult:
    """Run backtest on historical price data.

    Args:
        strategy: Strategy instance with analyze() method
        price_data: List of {"timestamp": int, "price": float, ...}
        initial_capital: Starting capital in ETH
    """
    capital = initial_capital
    position = 0.0
    entry_price = 0.0
    trades = []
    peak = initial_capital

    result = BacktestResult()

    for i, candle in enumerate(price_data):
        market_data = {
            "price": candle["price"],
            "timestamp": candle["timestamp"],
            "volume": candle.get("volume", 0),
            "history": price_data[max(0, i - 50):i],
        }

        signal = strategy.analyze(market_data)
        if not signal:
            continue

        if signal.action == "buy" and position == 0:
            amount = capital * 0.95  # Use 95% of capital
            position = amount / candle["price"]
            entry_price = candle["price"]
            capital -= amount
            trades.append({"type": "buy", "price": candle["price"], "amount": amount})

        elif signal.action == "sell" and position > 0:
            amount = position * candle["price"]
            pnl = amount - (position * entry_price)
            capital += amount
            position = 0
            trades.append({"type": "sell", "price": candle["price"], "pnl": pnl})

            if pnl > 0:
                result.winning_trades += 1
            else:
                result.losing_trades += 1
            result.total_pnl += pnl

        # Track drawdown
        portfolio_value = capital + (position * candle["price"])
        peak = max(peak, portfolio_value)
        drawdown = (peak - portfolio_value) / peak
        result.max_drawdown = max(result.max_drawdown, drawdown)

    result.total_trades = len(trades)
    result.trades = trades
    result.win_rate = result.winning_trades / max(result.total_trades, 1)

    return result
