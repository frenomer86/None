"""Trading strategies. A strategy turns closed candles into a Signal.

To add your own, subclass Strategy, implement evaluate(), and register it in
STRATEGIES. The engine handles sizing, stops, risk limits and order placement.
"""
from __future__ import annotations

from typing import Sequence

from .indicators import adx, atr, ema
from .models import Candle, Signal


class Strategy:
    #: minimum number of closed candles evaluate() needs
    min_candles: int = 1

    def evaluate(self, candles: Sequence[Candle]) -> Signal | None:
        raise NotImplementedError


class EmaTrend(Strategy):
    """Trend following: enter when the fast EMA crosses the slow EMA while ADX
    shows a trending market; the engine exits when the trend flips."""

    def __init__(self, fast: int = 20, slow: int = 50, adx_period: int = 14,
                 adx_min: float = 20.0, atr_period: int = 14):
        if fast >= slow:
            raise ValueError("strategy.fast must be smaller than strategy.slow")
        self.fast, self.slow = fast, slow
        self.adx_period, self.adx_min, self.atr_period = adx_period, adx_min, atr_period
        self.min_candles = max(slow * 3, 2 * adx_period + 2, atr_period + 2)

    def evaluate(self, candles: Sequence[Candle]) -> Signal | None:
        if len(candles) < self.min_candles:
            return None
        highs = [c.high for c in candles]
        lows = [c.low for c in candles]
        closes = [c.close for c in candles]
        fast, slow = ema(closes, self.fast), ema(closes, self.slow)
        vol = atr(highs, lows, closes, self.atr_period)[-1]
        strength = adx(highs, lows, closes, self.adx_period)[-1]
        if None in (fast[-2], slow[-2], vol, strength) or vol <= 0:
            return None
        now = 1 if fast[-1] > slow[-1] else -1
        before = 1 if fast[-2] > slow[-2] else -1
        entry = now if now != before and strength >= self.adx_min else 0
        return Signal(entry=entry, trend=now, atr=vol)


STRATEGIES = {"ema_trend": EmaTrend}


def build_strategy(name: str, params: dict) -> Strategy:
    if name not in STRATEGIES:
        raise ValueError(f"unknown strategy {name!r}; available: {sorted(STRATEGIES)}")
    return STRATEGIES[name](**params)
