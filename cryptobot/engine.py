"""Core trading engine — orchestrates strategies, risk, and execution."""

from __future__ import annotations

import asyncio
import logging
import time
from pathlib import Path
from typing import Any

import yaml

from cryptobot.risk import RiskManager
from cryptobot.db import TradeDB
from cryptobot.data import PriceFeed

logger = logging.getLogger(__name__)


class TradingEngine:
    """Central engine that runs strategies, manages risk, and executes orders."""

    def __init__(
        self,
        config_path: str = "configs/default.yaml",
        mode: str = "paper",
        dry_run: bool = False,
    ):
        self.config = self._load_config(config_path)
        self.mode = mode
        self.dry_run = dry_run or mode == "paper"
        self.running = False

        self.db = TradeDB()
        self.risk = RiskManager(self.config.get("risk", {}))
        self.price_feed = PriceFeed(self.config.get("data", {}))

        self._strategies: list[Any] = []
        self._positions: list[dict] = []
        self._exchange_clients: dict[str, Any] = {}

    @staticmethod
    def _load_config(path: str) -> dict:
        p = Path(path)
        if p.exists():
            with open(p) as f:
                return yaml.safe_load(f) or {}
        logger.warning("Config %s not found, using defaults", path)
        return {}

    def enable_strategies(self, names: list[str]):
        """Load and register strategies by name."""
        from cryptobot.strategies import STRATEGY_REGISTRY

        for name in names:
            cls = STRATEGY_REGISTRY.get(name.lower())
            if cls is None:
                logger.error("Unknown strategy: %s", name)
                continue
            strat_cfg = self.config.get("strategies", {}).get(name.lower(), {})
            instance = cls(config=strat_cfg, engine=self)
            self._strategies.append(instance)
            logger.info("Loaded strategy: %s", name)

    def _auto_load_strategies(self):
        """Load all strategies that are enabled in config."""
        from cryptobot.strategies import STRATEGY_REGISTRY

        strat_cfg = self.config.get("strategies", {})
        for name, cls in STRATEGY_REGISTRY.items():
            cfg = strat_cfg.get(name, {})
            if cfg.get("enabled", False):
                self._strategies.append(cls(config=cfg, engine=self))

    @property
    def active_strategies(self) -> list[str]:
        return [s.name for s in self._strategies]

    def start(self):
        """Start the main trading loop."""
        if not self._strategies:
            self._auto_load_strategies()

        if not self._strategies:
            logger.warning("No strategies enabled — nothing to do")
            return

        self.running = True
        tick = self.config.get("engine", {}).get("tick_interval", 5)
        logger.info("Engine started | mode=%s | strategies=%s | tick=%ds",
                     self.mode, self.active_strategies, tick)

        try:
            asyncio.run(self._run_loop(tick))
        except KeyboardInterrupt:
            logger.info("Shutting down…")
            self.running = False

    async def _run_loop(self, tick_interval: int):
        """Async main loop — fetch prices, run strategies, manage risk."""
        while self.running:
            try:
                prices = await self.price_feed.get_prices()
                for strategy in self._strategies:
                    signals = strategy.evaluate(prices)
                    for signal in signals:
                        await self._process_signal(signal, prices)
                await self.risk.check_open_positions(self._positions, prices)
                await asyncio.sleep(tick_interval)
            except Exception:
                logger.exception("Error in trading loop")
                await asyncio.sleep(tick_interval)

    async def _process_signal(self, signal: dict, prices: dict):
        """Validate signal through risk manager then execute."""
        if not self.risk.approve(signal, self._positions):
            logger.info("Signal rejected by risk manager: %s", signal)
            return

        symbol = signal["symbol"]
        price = prices.get(symbol, 0)
        if price <= 0:
            return

        if self.dry_run:
            logger.info("[PAPER] %s %s @ %.4f qty=%.6f",
                        signal["side"], symbol, price, signal.get("quantity", 0))
        else:
            await self._execute_order(signal, price)

        trade = {
            "strategy": signal.get("strategy", "unknown"),
            "symbol": symbol,
            "side": signal["side"],
            "price": price,
            "quantity": signal.get("quantity", 0),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.db.record_trade(trade)

        if signal["side"] == "BUY":
            self._positions.append({
                "symbol": symbol,
                "side": "LONG",
                "entry_price": price,
                "quantity": signal.get("quantity", 0),
                "stop_loss": signal.get("stop_loss"),
                "take_profit": signal.get("take_profit"),
            })

    async def _execute_order(self, signal: dict, price: float):
        """Execute order on the appropriate exchange."""
        logger.info("Executing %s %s @ %.4f", signal["side"], signal["symbol"], price)

    def get_open_positions(self) -> list[dict]:
        """Return open positions with current P&L."""
        enriched = []
        for pos in self._positions:
            current = self.price_feed.get_cached(pos["symbol"]) or pos["entry_price"]
            pnl = ((current - pos["entry_price"]) / pos["entry_price"]) * 100
            if pos.get("side") == "SHORT":
                pnl = -pnl
            enriched.append({**pos, "current_price": current, "pnl_pct": pnl})
        return enriched

    def stop(self):
        self.running = False
