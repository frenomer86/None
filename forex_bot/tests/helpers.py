"""Synthetic price series for tests only. Not evidence of strategy performance."""
import math
import random
from datetime import datetime, timedelta, timezone

from forexbot.models import Candle

START = datetime(2024, 1, 1, 22, 0, tzinfo=timezone.utc)  # a Monday evening


def make_candles(n=1500, start_price=1.10, step_minutes=15, seed=1, drift=None,
                 vol=0.0006, start=START):
    """Random walk with a slow sine drift so trends (and crossovers) occur."""
    rng = random.Random(seed)
    price, out = start_price, []
    for i in range(n):
        d = drift(i) if drift else 0.00015 * math.sin(i / 120)
        close = price + d + rng.gauss(0, vol)
        high = max(price, close) + abs(rng.gauss(0, vol / 2))
        low = min(price, close) - abs(rng.gauss(0, vol / 2))
        out.append(Candle(start + timedelta(minutes=step_minutes * i),
                          price, high, low, close))
        price = close
    return out
