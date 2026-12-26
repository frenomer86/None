"""Plain data types shared by brokers, strategy and engine."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

GRANULARITY_SECONDS = {
    "M1": 60, "M5": 300, "M15": 900, "M30": 1800,
    "H1": 3600, "H4": 14400, "D": 86400,
}


@dataclass(frozen=True)
class Candle:
    time: datetime  # bar open time, timezone-aware UTC
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0


@dataclass(frozen=True)
class Quote:
    bid: float
    ask: float
    tradeable: bool = True

    @property
    def mid(self) -> float:
        return (self.bid + self.ask) / 2

    @property
    def spread(self) -> float:
        return self.ask - self.bid


@dataclass(frozen=True)
class Account:
    equity: float   # balance + unrealised P/L
    balance: float
    currency: str


@dataclass(frozen=True)
class InstrumentSpec:
    pip_size: float     # 0.0001 for most pairs, 0.01 for JPY pairs
    precision: int      # decimals the broker accepts in prices
    min_units: int = 1


@dataclass
class Trade:
    id: str
    instrument: str
    units: int          # signed: positive long, negative short
    entry_price: float
    stop_loss: float | None = None
    take_profit: float | None = None
    unrealized_pl: float = 0.0

    @property
    def direction(self) -> int:
        return 1 if self.units > 0 else -1


@dataclass(frozen=True)
class Signal:
    entry: int   # +1 open long, -1 open short, 0 nothing
    trend: int   # +1 / -1: current regime, used to exit positions against it
    atr: float   # volatility in price units, used for stop distances
