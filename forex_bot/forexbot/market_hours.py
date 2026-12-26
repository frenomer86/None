"""Forex session calendar: open Sunday 17:00 to Friday 17:00 New York time."""
from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
ROLLOVER_HOUR = 17


def is_market_open(now: datetime) -> bool:
    ny = now.astimezone(NY)
    wd = ny.weekday()  # Monday = 0
    if wd == 5:
        return False
    if wd == 4:
        return ny.hour < ROLLOVER_HOUR
    if wd == 6:
        return ny.hour >= ROLLOVER_HOUR
    return True


def time_to_weekend_close(now: datetime) -> timedelta:
    """Time left until Friday's close. Zero when the market is closed."""
    if not is_market_open(now):
        return timedelta(0)
    ny = now.astimezone(NY)
    days = (4 - ny.weekday()) % 7
    close = (ny + timedelta(days=days)).replace(
        hour=ROLLOVER_HOUR, minute=0, second=0, microsecond=0)
    return close - ny


def trading_day(now: datetime) -> str:
    """Trading days roll over at 17:00 New York, like broker statements."""
    return (now.astimezone(NY) - timedelta(hours=ROLLOVER_HOUR)).date().isoformat()
