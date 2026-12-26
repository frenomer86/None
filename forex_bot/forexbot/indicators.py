"""Technical indicators on plain lists. Values before warm-up are None."""
from __future__ import annotations

from typing import Sequence


def ema(values: Sequence[float], period: int) -> list[float | None]:
    out: list[float | None] = [None] * len(values)
    if len(values) < period:
        return out
    k = 2 / (period + 1)
    prev = sum(values[:period]) / period
    out[period - 1] = prev
    for i in range(period, len(values)):
        prev = values[i] * k + prev * (1 - k)
        out[i] = prev
    return out


def _wilder(values: Sequence[float], period: int) -> list[float | None]:
    """Wilder smoothing (RMA), seeded with a simple average."""
    out: list[float | None] = [None] * len(values)
    if len(values) < period:
        return out
    prev = sum(values[:period]) / period
    out[period - 1] = prev
    for i in range(period, len(values)):
        prev = (prev * (period - 1) + values[i]) / period
        out[i] = prev
    return out


def true_ranges(highs, lows, closes) -> list[float]:
    trs = [highs[0] - lows[0]]
    for i in range(1, len(closes)):
        trs.append(max(highs[i] - lows[i],
                       abs(highs[i] - closes[i - 1]),
                       abs(lows[i] - closes[i - 1])))
    return trs


def atr(highs, lows, closes, period: int = 14) -> list[float | None]:
    return _wilder(true_ranges(highs, lows, closes), period)


def adx(highs, lows, closes, period: int = 14) -> list[float | None]:
    n = len(closes)
    out: list[float | None] = [None] * n
    if n < 2 * period + 1:
        return out
    plus_dm, minus_dm = [], []
    for i in range(1, n):
        up, down = highs[i] - highs[i - 1], lows[i - 1] - lows[i]
        plus_dm.append(up if up > down and up > 0 else 0.0)
        minus_dm.append(down if down > up and down > 0 else 0.0)
    tr = _wilder(true_ranges(highs, lows, closes)[1:], period)
    pdm, mdm = _wilder(plus_dm, period), _wilder(minus_dm, period)
    dx: list[float] = []
    for t, p, m in zip(tr, pdm, mdm):
        if t is None:
            continue
        if t == 0:
            dx.append(0.0)
            continue
        pdi, mdi = 100 * p / t, 100 * m / t
        dx.append(0.0 if pdi + mdi == 0 else 100 * abs(pdi - mdi) / (pdi + mdi))
    smoothed = _wilder(dx, period)
    offset = n - len(smoothed)
    for i, v in enumerate(smoothed):
        out[i + offset] = v
    return out
