"""SQLite database for trade history."""

import sqlite3
import time
from pathlib import Path

DB_PATH = Path.home() / ".cryptobot" / "trades.db"


def get_db(db_path: str | Path | None = None) -> sqlite3.Connection:
    path = Path(db_path) if db_path else DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    _init_tables(conn)
    return conn


def _init_tables(conn):
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp INTEGER NOT NULL,
            strategy TEXT NOT NULL,
            pair TEXT NOT NULL,
            side TEXT NOT NULL,
            price REAL NOT NULL,
            amount REAL NOT NULL,
            pnl REAL DEFAULT 0,
            tx_hash TEXT DEFAULT '',
            status TEXT DEFAULT 'pending'
        );
        CREATE TABLE IF NOT EXISTS portfolio (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp INTEGER NOT NULL,
            balance REAL NOT NULL,
            positions TEXT DEFAULT '{}'
        );
    """)
    conn.commit()


def save_trade(conn, strategy, pair, side, price, amount, pnl=0, tx_hash="", status="completed"):
    conn.execute("""
        INSERT INTO trades (timestamp, strategy, pair, side, price, amount, pnl, tx_hash, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (int(time.time()), strategy, pair, side, price, amount, pnl, tx_hash, status))
    conn.commit()


def get_trades(conn, limit=50):
    return conn.execute("SELECT * FROM trades ORDER BY timestamp DESC LIMIT ?", (limit,)).fetchall()


def get_pnl_summary(conn):
    rows = conn.execute("""
        SELECT strategy, COUNT(*) as trades, SUM(pnl) as total_pnl,
               SUM(CASE WHEN pnl > 0 THEN 1 ELSE 0 END) as wins
        FROM trades WHERE status = 'completed'
        GROUP BY strategy
    """).fetchall()
    return [dict(r) for r in rows]
