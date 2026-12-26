from datetime import datetime, timedelta, timezone

import pytest

from forexbot.config import Config, RiskConfig, load_config
from forexbot.indicators import adx, atr, ema
from forexbot.market_hours import is_market_open, time_to_weekend_close, trading_day
from forexbot.models import InstrumentSpec
from forexbot.risk import RiskManager
from forexbot.state import State, StateStore
from forexbot.strategy import EmaTrend
from helpers import make_candles

UTC = timezone.utc
SPEC = InstrumentSpec(pip_size=0.0001, precision=5)


def test_ema_matches_hand_calculation():
    out = ema([1, 2, 3, 4, 5], 3)
    assert out[:2] == [None, None]
    assert out[2] == pytest.approx(2.0)   # SMA seed
    assert out[3] == pytest.approx(3.0)   # 4*0.5 + 2*0.5
    assert out[4] == pytest.approx(4.0)


def test_atr_of_constant_range_is_that_range():
    n = 40
    highs, lows, closes = [1.01] * n, [1.00] * n, [1.005] * n
    assert atr(highs, lows, closes, 14)[-1] == pytest.approx(0.01)


def test_adx_high_in_trend_low_in_chop():
    up = [1 + 0.001 * i for i in range(100)]
    trend = adx([p + 0.0005 for p in up], [p - 0.0005 for p in up], up, 14)[-1]
    flat = [1 + 0.001 * (i % 2) for i in range(100)]
    chop = adx([p + 0.0005 for p in flat], [p - 0.0005 for p in flat], flat, 14)[-1]
    assert trend > 60 and chop < 20


def test_market_hours_follow_new_york_close():
    # January: New York is UTC-5, so the week closes Friday 22:00 UTC.
    assert is_market_open(datetime(2024, 1, 5, 21, 59, tzinfo=UTC))
    assert not is_market_open(datetime(2024, 1, 5, 22, 0, tzinfo=UTC))
    assert not is_market_open(datetime(2024, 1, 6, 12, 0, tzinfo=UTC))
    assert not is_market_open(datetime(2024, 1, 7, 21, 59, tzinfo=UTC))
    assert is_market_open(datetime(2024, 1, 7, 22, 0, tzinfo=UTC))
    # July: daylight time, UTC-4, close moves to 21:00 UTC.
    assert not is_market_open(datetime(2024, 7, 5, 21, 0, tzinfo=UTC))
    assert time_to_weekend_close(datetime(2024, 1, 5, 20, 0, tzinfo=UTC)) == timedelta(hours=2)
    assert time_to_weekend_close(datetime(2024, 1, 7, 22, 0, tzinfo=UTC)) == timedelta(days=5)


def test_trading_day_rolls_at_5pm_new_york():
    assert trading_day(datetime(2024, 1, 3, 21, 59, tzinfo=UTC)) == "2024-01-02"
    assert trading_day(datetime(2024, 1, 3, 22, 0, tzinfo=UTC)) == "2024-01-03"


def test_position_size_risks_the_configured_fraction():
    risk = RiskManager(RiskConfig(risk_per_trade=0.01, max_leverage=50), State())
    units = risk.position_size(10_000, stop_distance=0.0020, price=1.10,
                               quote_to_account=1.0, spec=SPEC)
    assert units == 50_000                       # 50,000 * 0.0020 = $100 = 1%
    # JPY quote: 1 JPY = 0.0065 USD, 30-pip stop.
    units = risk.position_size(10_000, 0.30, 150.0, 0.0065, SPEC)
    assert units * 0.30 * 0.0065 == pytest.approx(100, rel=0.01)


def test_position_size_capped_by_leverage_and_minimum():
    risk = RiskManager(RiskConfig(risk_per_trade=0.01, max_leverage=2), State())
    assert risk.position_size(10_000, 0.0001, 1.0, 1.0, SPEC) == 20_000
    assert risk.position_size(10_000, 0.0020, 1.10, 1.0,
                              InstrumentSpec(0.0001, 5, min_units=10**9)) == 0
    assert risk.position_size(10_000, 0, 1.10, 1.0, SPEC) == 0


def test_daily_loss_blocks_entries_until_next_day():
    risk = RiskManager(RiskConfig(max_daily_loss=0.02), State())
    day1 = datetime(2024, 1, 3, 12, 0, tzinfo=UTC)
    assert risk.update(10_000, day1) is None
    assert risk.entry_block(10_000, 0) is None
    assert risk.entry_block(9_790, 0) == "daily loss limit reached"
    risk.update(9_790, day1 + timedelta(days=1))
    assert risk.entry_block(9_790, 0) is None
    assert risk.entry_block(9_790, 3) == "max open trades reached"


def test_drawdown_kill_switch():
    risk = RiskManager(RiskConfig(max_drawdown=0.10), State())
    now = datetime(2024, 1, 3, 12, 0, tzinfo=UTC)
    assert risk.update(10_000, now) is None
    assert risk.update(12_000, now) is None
    assert risk.update(10_900, now) is None      # -9.2% from the 12,000 peak
    assert "drawdown" in risk.update(10_800, now)  # -10%


def test_strategy_signals_on_crossover_only():
    strat = EmaTrend(fast=5, slow=10, adx_min=0)
    # Long decline, then a sharp rally: exactly one bullish cross.
    drift = lambda i: -0.0005 if i < 60 else 0.0015
    candles = make_candles(90, drift=drift, vol=0.00005)
    entries = [strat.evaluate(candles[:i]) for i in range(strat.min_candles, 91)]
    longs = [s for s in entries if s and s.entry == 1]
    assert len(longs) == 1 and not any(s.entry == -1 for s in entries if s)
    assert entries[-1].trend == 1 and entries[-1].atr > 0
    assert strat.evaluate(candles[:5]) is None
    with pytest.raises(ValueError):
        EmaTrend(fast=50, slow=20)


def test_adx_filter_suppresses_entries():
    candles = make_candles(600, seed=3)
    def count(adx_min):
        s = EmaTrend(fast=5, slow=10, adx_min=adx_min)
        return sum(1 for i in range(s.min_candles, 601)
                   if (sig := s.evaluate(candles[:i])) and sig.entry)
    assert count(0) > count(30) and count(101) == 0


def test_state_round_trip_and_journal(tmp_path):
    store = StateStore(tmp_path)
    state = State(peak_equity=123.0, halted=True, halt_reason="x", last_bar={"EUR_USD": "t"})
    store.save(state)
    store.journal("open", units=5)
    assert StateStore(tmp_path).load() == state
    assert '"event": "open"' in (tmp_path / "journal.jsonl").read_text()


def test_config_validation(tmp_path):
    good = tmp_path / "c.yaml"
    good.write_text("instruments: [EUR_USD]\nrisk:\n  risk_per_trade: 0.01\n")
    assert load_config(good).risk.risk_per_trade == 0.01
    for bad in ("risk:\n  risk_per_trade: 0.5\n", "typo_option: 1\n",
                "environment: real\n", "instruments: [EURUSD]\n",
                "risk:\n  max_drawdwn: 0.1\n"):
        f = tmp_path / "bad.yaml"
        f.write_text(bad)
        with pytest.raises(ValueError):
            load_config(f)
    Config().validate()
    load_config("config.example.yaml")
