"""Risk management: position sizing and the limits that stop the bot trading."""
from __future__ import annotations

import math
from datetime import datetime

from .config import RiskConfig
from .market_hours import trading_day
from .models import InstrumentSpec
from .state import State


class RiskManager:
    def __init__(self, cfg: RiskConfig, state: State):
        self.cfg, self.state = cfg, state

    def update(self, equity: float, now: datetime) -> str | None:
        """Record equity. Returns a reason when the drawdown kill switch trips."""
        s = self.state
        day = trading_day(now)
        if day != s.day:
            s.day, s.day_start_equity = day, equity
        s.peak_equity = max(s.peak_equity, equity)
        if s.peak_equity > 0:
            drawdown = 1 - equity / s.peak_equity
            if drawdown >= self.cfg.max_drawdown - 1e-9:  # tolerate float rounding
                return (f"drawdown {drawdown:.1%} from peak {s.peak_equity:.2f} "
                        f"reached the {self.cfg.max_drawdown:.0%} limit")
        return None

    def entry_block(self, equity: float, open_trades: int) -> str | None:
        """Reason new entries are not allowed right now, or None."""
        s = self.state
        if s.halted:
            return f"halted: {s.halt_reason}"
        if open_trades >= self.cfg.max_open_trades:
            return "max open trades reached"
        if s.day_start_equity > 0 and \
                equity <= s.day_start_equity * (1 - self.cfg.max_daily_loss):
            return "daily loss limit reached"
        return None

    def position_size(self, equity: float, stop_distance: float, price: float,
                      quote_to_account: float, spec: InstrumentSpec) -> int:
        """Units such that hitting the stop loses risk_per_trade of equity,
        capped by max_leverage. Returns 0 when no valid size exists."""
        if equity <= 0 or stop_distance <= 0 or quote_to_account <= 0 or price <= 0:
            return 0
        by_risk = equity * self.cfg.risk_per_trade / (stop_distance * quote_to_account)
        by_leverage = equity * self.cfg.max_leverage / (price * quote_to_account)
        units = math.floor(min(by_risk, by_leverage))
        return units if units >= spec.min_units else 0
