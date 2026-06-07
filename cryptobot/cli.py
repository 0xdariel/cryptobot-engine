"""Click CLI for cryptobot-engine."""

from __future__ import annotations

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()


@click.group()
@click.version_option(package_name="cryptobot-engine")
def main():
    """🤖 cryptobot-engine — Modular crypto trading bot."""
    pass


@main.command()
@click.option("--config", "-c", default="configs/default.yaml", help="Config file path")
@click.option("--strategy", "-s", multiple=True, help="Strategy to run (can repeat)")
@click.option("--dry-run", is_flag=True, help="Simulate without real trades")
def run(config: str, strategy: tuple[str, ...], dry_run: bool):
    """Start the live trading engine."""
    from cryptobot.engine import TradingEngine
    console.print(Panel("🚀 Starting CryptoBot Engine", style="bold green"))
    engine = TradingEngine(config_path=config, mode="live", dry_run=dry_run)
    if strategy:
        engine.enable_strategies(list(strategy))
    engine.start()


@main.command()
@click.option("--config", "-c", default="configs/default.yaml", help="Config file path")
@click.option("--strategy", "-s", required=True, help="Strategy to backtest")
@click.option("--start", help="Start date (YYYY-MM-DD)")
@click.option("--end", help="End date (YYYY-MM-DD)")
@click.option("--capital", type=float, default=10000.0, help="Initial capital")
def backtest(config: str, strategy: str, start: str | None, end: str | None, capital: float):
    """Run a backtest on historical data."""
    from cryptobot.backtest import BacktestEngine
    console.print(Panel(f"📊 Backtesting: {strategy}", style="bold cyan"))
    bt = BacktestEngine(config_path=config, initial_capital=capital)
    results = bt.run(strategy_name=strategy, start_date=start, end_date=end)
    _display_backtest_results(results)


@main.command()
@click.option("--config", "-c", default="configs/default.yaml", help="Config file path")
@click.option("--strategy", "-s", multiple=True, help="Strategy to paper trade")
def paper(config: str, strategy: tuple[str, ...]):
    """Start paper trading (simulated, no real funds)."""
    from cryptobot.engine import TradingEngine
    console.print(Panel("📝 Starting Paper Trading Mode", style="bold yellow"))
    engine = TradingEngine(config_path=config, mode="paper")
    if strategy:
        engine.enable_strategies(list(strategy))
    engine.start()


@main.command()
@click.option("--config", "-c", default="configs/default.yaml", help="Config file path")
def status(config: str):
    """Show current bot status and open positions."""
    from cryptobot.db import TradeDB
    from cryptobot.engine import TradingEngine

    engine = TradingEngine(config_path=config, mode="paper")
    positions = engine.get_open_positions()

    table = Table(title="🤖 Bot Status", show_lines=True)
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("Mode", engine.mode)
    table.add_row("Active Strategies", ", ".join(engine.active_strategies) or "None")
    table.add_row("Open Positions", str(len(positions)))

    console.print(table)

    if positions:
        pos_table = Table(title="Open Positions", show_lines=True)
        pos_table.add_column("Symbol", style="bold")
        pos_table.add_column("Side")
        pos_table.add_column("Entry Price")
        pos_table.add_column("Current Price")
        pos_table.add_column("P&L %")
        for p in positions:
            pos_table.add_row(
                p["symbol"], p["side"],
                f"${p['entry_price']:.2f}",
                f"${p['current_price']:.2f}",
                f"{p['pnl_pct']:+.2f}%",
            )
        console.print(pos_table)


@main.command()
@click.option("--limit", "-n", default=20, help="Number of trades to show")
@click.option("--strategy", "-s", help="Filter by strategy")
def history(limit: int, strategy: str | None):
    """Show trade history."""
    from cryptobot.db import TradeDB

    db = TradeDB()
    trades = db.get_trades(limit=limit, strategy=strategy)

    table = Table(title="📜 Trade History", show_lines=True)
    table.add_column("Time", style="dim")
    table.add_column("Strategy", style="cyan")
    table.add_column("Symbol", style="bold")
    table.add_column("Side")
    table.add_column("Price")
    table.add_column("Amount")
    table.add_column("P&L")

    for t in trades:
        pnl_style = "green" if t["pnl"] >= 0 else "red"
        table.add_row(
            t["timestamp"], t["strategy"], t["symbol"],
            t["side"], f"${t['price']:.4f}",
            f"{t['amount']:.6f}",
            f"[{pnl_style}]{t['pnl']:+.2f}[/]",
        )
    console.print(table)


def _display_backtest_results(results: dict):
    """Display backtest results in a rich table."""
    table = Table(title="📊 Backtest Results", show_lines=True)
    table.add_column("Metric", style="cyan", width=25)
    table.add_column("Value", style="bold green", width=20)

    table.add_row("Total Return", f"{results.get('total_return_pct', 0):+.2f}%")
    table.add_row("Total Trades", str(results.get("total_trades", 0)))
    table.add_row("Win Rate", f"{results.get('win_rate', 0):.1f}%")
    table.add_row("Max Drawdown", f"{results.get('max_drawdown_pct', 0):.2f}%")
    table.add_row("Sharpe Ratio", f"{results.get('sharpe_ratio', 0):.2f}")
    table.add_row("Profit Factor", f"{results.get('profit_factor', 0):.2f}")
    table.add_row("Final Capital", f"${results.get('final_capital', 0):,.2f}")

    console.print(table)


if __name__ == "__main__":
    main()
