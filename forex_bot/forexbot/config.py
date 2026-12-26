"""Configuration: YAML file -> validated dataclasses. Secrets come from env."""
from __future__ import annotations

from dataclasses import dataclass, field, fields
from pathlib import Path

import yaml

from .models import GRANULARITY_SECONDS


@dataclass
class RiskConfig:
    risk_per_trade: float = 0.005      # fraction of equity lost if the stop is hit
    max_open_trades: int = 3
    max_daily_loss: float = 0.02       # no new entries for the rest of the trading day
    max_drawdown: float = 0.10         # from peak equity: flatten and halt until reset
    max_leverage: float = 5.0          # cap on total notional / equity per trade
    max_spread_pips: float = 2.5
    sl_atr_mult: float = 2.0
    tp_atr_mult: float = 3.0           # 0 disables the take-profit
    trail_atr_mult: float = 0.0        # 0 disables the trailing stop
    no_entry_hours_before_weekend: float = 2.0
    flatten_before_weekend: bool = False


@dataclass
class Config:
    instruments: list[str] = field(default_factory=lambda: ["EUR_USD"])
    granularity: str = "M15"
    environment: str = "practice"      # practice | live
    poll_seconds: int = 20
    lookback: int = 250
    strategy: str = "ema_trend"
    strategy_params: dict = field(default_factory=dict)
    risk: RiskConfig = field(default_factory=RiskConfig)
    state_dir: str = "state"

    def validate(self) -> None:
        r = self.risk
        if not self.instruments:
            raise ValueError("instruments must not be empty")
        for inst in self.instruments:
            if len(inst.split("_")) != 2:
                raise ValueError(f"instrument {inst!r} must look like EUR_USD")
        if self.granularity not in GRANULARITY_SECONDS:
            raise ValueError(f"granularity must be one of {sorted(GRANULARITY_SECONDS)}")
        if self.environment not in ("practice", "live"):
            raise ValueError("environment must be 'practice' or 'live'")
        if not 0 < r.risk_per_trade <= 0.05:
            raise ValueError("risk.risk_per_trade must be in (0, 0.05]")
        if not 0 < r.max_daily_loss < 1 or not 0 < r.max_drawdown < 1:
            raise ValueError("risk.max_daily_loss and risk.max_drawdown must be in (0, 1)")
        if r.sl_atr_mult <= 0 or r.tp_atr_mult < 0 or r.trail_atr_mult < 0:
            raise ValueError("risk ATR multipliers must be positive (tp/trail may be 0)")
        if r.max_open_trades < 1 or r.max_leverage <= 0 or self.poll_seconds < 1:
            raise ValueError("max_open_trades, max_leverage and poll_seconds must be positive")


def _build(cls, data: dict, where: str):
    known = {f.name for f in fields(cls)}
    unknown = set(data) - known
    if unknown:
        raise ValueError(f"unknown {where} option(s): {sorted(unknown)}")
    return cls(**data)


def load_config(path: str | Path) -> Config:
    raw = yaml.safe_load(Path(path).read_text()) or {}
    raw["risk"] = _build(RiskConfig, raw.get("risk") or {}, "risk")
    cfg = _build(Config, raw, "config")
    cfg.validate()
    return cfg
