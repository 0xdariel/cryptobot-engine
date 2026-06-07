# 🤖 CryptoBot Engine

**Modular crypto trading bot framework** — sniper, grid, DCA, and arbitrage strategies with backtesting & paper trading across multiple DEXes.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://python.org)

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🎯 **Sniper** | Buy new tokens immediately after listing |
| 📐 **Grid** | Automated grid trading within price ranges |
| 💰 **DCA** | Dollar-cost averaging at regular intervals |
| 🔄 **Arbitrage** | Cross-DEX price difference exploitation |
| 📊 **Backtest** | Test strategies on historical data |
| 🧪 **Paper Trading** | Simulate trades without real money |
| ⚠️ **Risk Management** | Stop-loss, take-profit, position sizing |
| 🔗 **Multi-DEX** | Uniswap V3, Jupiter (Solana), more coming |

## 🏗️ Architecture

```
cryptobot-engine/
├── cryptobot/
│   ├── engine.py           # Core trading engine
│   ├── cli.py              # Click CLI (5 commands)
│   ├── strategies/
│   │   ├── base.py         # Abstract strategy interface
│   │   ├── sniper.py       # New token sniper
│   │   ├── grid.py         # Grid trading
│   │   ├── dca.py          # Dollar-cost averaging
│   │   └── arbitrage.py    # Cross-DEX arbitrage
│   ├── exchanges/
│   │   ├── base.py         # Abstract exchange interface
│   │   ├── uniswap.py      # Uniswap V3 connector
│   │   └── jupiter.py      # Jupiter (Solana) connector
│   ├── backtest.py         # Backtesting engine
│   ├── risk.py             # Risk management
│   ├── data.py             # Market data feeds
│   └── db.py               # SQLite trade history
└── configs/
    └── default.yaml        # Default configuration
```

## 🚀 Quick Start

```bash
git clone https://github.com/0xdariel/cryptobot-engine.git
cd cryptobot-engine
pip install -e .

# Run backtest
cryptobot backtest --strategy dca --pair ETH --days 30

# Paper trading
cryptobot paper --strategy grid --config configs/default.yaml

# Live trading (use with caution!)
cryptobot run --strategy sniper --config configs/default.yaml

# Check trade history
cryptobot history --limit 20

# View portfolio status
cryptobot status
```

## 📐 Strategy Details

### 🎯 Sniper
Buys tokens immediately after listing on DEX. Uses:
- Mempool monitoring for new pair creation
- Liquidity depth check before buying
- Auto-sell after target profit or stop loss

### 📐 Grid
Places buy/sell orders at regular price intervals:
- Configurable grid bounds (upper/lower price)
- Automatic order replacement after fills
- Works best in sideways markets

### 💰 DCA (Dollar-Cost Averaging)
Buys fixed amount at regular intervals:
- Configurable interval (hourly, daily, weekly)
- Reduces impact of volatility
- Simplest strategy, good for long-term

### 🔄 Arbitrage
Exploits price differences across DEXes:
- Monitors multiple DEXes simultaneously
- Calculates spread after gas costs
- Executes when spread > threshold

## ⚠️ Risk Management

```yaml
risk:
  max_position_pct: 0.10    # Max 10% per position
  stop_loss_pct: 0.05       # 5% stop loss
  take_profit_pct: 0.15     # 15% take profit
  max_daily_loss: 0.10      # Max 10% daily loss
  max_open_positions: 5
  min_liquidity: 10000      # Min $10k liquidity
```

## 📊 Backtest Results Example

```
📊 Backtest Results
========================================
Total Trades:   45
Win Rate:       62.2%
Total PnL:      +1.2340 ETH
Max Drawdown:   8.50%
Sharpe Ratio:   1.85
Winners:        28
Losers:         17
```

## 📝 License

MIT — see [LICENSE](LICENSE)

---

Built by [@0xdariel](https://github.com/0xdariel) 🤖
