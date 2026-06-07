"""Demo script."""

from cryptobot.strategies.grid import GridStrategy
from cryptobot.strategies.dca import DCAStrategy
from cryptobot.backtest import run_backtest
from cryptobot.data import get_historical_prices

print("🤖 CryptoBot Engine — Demo")
print("=" * 40)

# Fetch historical data
print("\n📊 Fetching ETH price data (30 days)...")
prices = get_historical_prices("ethereum", days=30)
print(f"   Got {len(prices)} data points")

# Run DCA backtest
print("\n🔄 Running DCA strategy backtest...")
dca = DCAStrategy({"interval_hours": 24, "amount_per_buy": 0.1})
result = run_backtest(dca, prices, initial_capital=10.0)
print(result.summary())

# Run Grid backtest
print("\n📐 Running Grid strategy backtest...")
grid = GridStrategy({
    "lower_bound": min(p["price"] for p in prices) * 0.95,
    "upper_bound": max(p["price"] for p in prices) * 1.05,
    "grid_count": 10,
})
result = run_backtest(grid, prices, initial_capital=10.0)
print(result.summary())
