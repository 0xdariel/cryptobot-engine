"""Risk management module."""

from __future__ import annotations
from dataclasses import dataclass


@dataclass
class RiskConfig:
    max_position_pct: float = 0.10  # Max 10% of portfolio per position
    stop_loss_pct: float = 0.05  # 5% stop loss
    take_profit_pct: float = 0.15  # 15% take profit
    max_daily_loss: float = 0.10  # Max 10% daily loss
    max_open_positions: int = 5
    min_liquidity: float = 10000  # Min $10k liquidity


class RiskManager:
    """Manages risk for trading operations."""

    def __init__(self, config: RiskConfig | None = None):
        self.config = config or RiskConfig()
        self.daily_pnl = 0.0
        self.open_positions = 0

    def can_open_position(self, portfolio_value: float, position_size: float) -> tuple[bool, str]:
        """Check if a new position can be opened."""
        # Check position size
        if position_size > portfolio_value * self.config.max_position_pct:
            return False, f"Position too large (max {self.config.max_position_pct:.0%})"

        # Check daily loss limit
        if abs(self.daily_pnl) > portfolio_value * self.config.max_daily_loss:
            return False, "Daily loss limit reached"

        # Check max open positions
        if self.open_positions >= self.config.max_open_positions:
            return False, f"Max {self.config.max_open_positions} open positions"

        return True, "OK"

    def get_stop_loss(self, entry_price: float) -> float:
        """Calculate stop loss price."""
        return entry_price * (1 - self.config.stop_loss_pct)

    def get_take_profit(self, entry_price: float) -> float:
        """Calculate take profit price."""
        return entry_price * (1 + self.config.take_profit_pct)

    def should_stop_loss(self, entry_price: float, current_price: float) -> bool:
        """Check if stop loss should trigger."""
        return current_price <= self.get_stop_loss(entry_price)

    def should_take_profit(self, entry_price: float, current_price: float) -> bool:
        """Check if take profit should trigger."""
        return current_price >= self.get_take_profit(entry_price)

    def calculate_position_size(self, portfolio_value: float, risk_per_trade: float = 0.02) -> float:
        """Calculate position size based on risk tolerance."""
        return portfolio_value * min(risk_per_trade, self.config.max_position_pct)

    def reset_daily(self):
        """Reset daily PnL tracking."""
        self.daily_pnl = 0.0
