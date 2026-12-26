"""Backtesting: replay CSV candles through the same Engine used live."""
from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path

from .broker.sim import SimBroker
from .config import Config
from .engine import Engine
from .models import Candle
from .state import StateStore
from .strategy import build_strategy


def _parse_time(value: str) -> datetime:
    try:
        return datetime.fromtimestamp(float(value), tz=timezone.utc)
    except ValueError:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def load_csv(path: str | Path) -> list[Candle]:
    """CSV with a header: time (ISO-8601 or epoch seconds, UTC), open, high,
    low, close and optionally volume. Column names are case-insensitive."""
    with open(path, newline="") as fh:
        reader = csv.DictReader(fh)
        rows = [{k.strip().lower(): v for k, v in row.items() if k} for row in reader]
    candles = []
    for row in rows:
        when = row.get("time") or row.get("date") or row.get("datetime") or row.get("timestamp")
        if when is None:
            raise ValueError(f"{path}: need a time/date/datetime/timestamp column")
        candles.append(Candle(_parse_time(when), float(row["open"]), float(row["high"]),
                              float(row["low"]), float(row["close"]),
                              float(row.get("volume") or 0)))
    candles.sort(key=lambda c: c.time)
    return candles


def save_csv(path: str | Path, candles: list[Candle]) -> None:
    with open(path, "w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["time", "open", "high", "low", "close", "volume"])
        for c in candles:
            writer.writerow([c.time.isoformat(), c.open, c.high, c.low, c.close, c.volume])


def run_backtest(cfg: Config, data: dict[str, list[Candle]], balance: float = 10_000.0,
                 spread_pips: float = 1.0, slippage_pips: float = 0.2) -> dict:
    missing = [i for i in cfg.instruments if i not in data]
    if missing:
        raise ValueError(f"no data supplied for {missing}")
    broker = SimBroker(data, balance, spread_pips=spread_pips, slippage_pips=slippage_pips)
    engine = Engine(cfg, broker, build_strategy(cfg.strategy, cfg.strategy_params),
                    StateStore(None))
    times = sorted({c.time for bars in data.values() for c in bars})
    peak, max_dd, halted_at = balance, 0.0, None
    for t in times:
        broker.advance(t)
        if all(broker.cursor[i] >= 0 for i in data):  # every series has started
            engine.step(t + engine.bar)
        equity = broker.account().equity
        peak = max(peak, equity)
        max_dd = max(max_dd, 1 - equity / peak)
        if engine.state.halted and halted_at is None:
            halted_at = t.isoformat()
    for trade in broker.open_trades():
        broker.close_trade(trade)
        broker.closed[-1]["reason"] = "end of data"

    wins = [t["pnl"] for t in broker.closed if t["pnl"] > 0]
    losses = [-t["pnl"] for t in broker.closed if t["pnl"] <= 0]
    n = len(broker.closed)
    return {
        "start": times[0].isoformat() if times else None,
        "end": times[-1].isoformat() if times else None,
        "bars": len(times),
        "start_balance": balance,
        "end_balance": round(broker.balance, 2),
        "return_pct": round(100 * (broker.balance / balance - 1), 2),
        "max_drawdown_pct": round(100 * max_dd, 2),
        "trades": n,
        "win_rate_pct": round(100 * len(wins) / n, 1) if n else None,
        "profit_factor": round(sum(wins) / sum(losses), 2) if sum(losses) > 0 else None,
        "avg_r": round(sum(t["r"] for t in broker.closed) / n, 3) if n else None,
        "kill_switch_tripped_at": halted_at,
        "closed_trades": broker.closed,
    }
