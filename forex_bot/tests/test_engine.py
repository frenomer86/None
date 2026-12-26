"""Engine, simulator, backtest and OANDA adapter behaviour."""
import json
from datetime import datetime, timedelta, timezone

import pytest

from forexbot.backtest import load_csv, run_backtest, save_csv
from forexbot.broker import BrokerError
from forexbot.broker.oanda import OandaBroker
from forexbot.broker.sim import SimBroker
from forexbot.config import Config, RiskConfig
from forexbot.engine import Engine
from forexbot.models import Candle, Signal
from forexbot.state import StateStore
from forexbot.strategy import Strategy
from helpers import START, make_candles

BAR = timedelta(minutes=15)


class Scripted(Strategy):
    """Emits a preset Signal keyed by the index of the latest candle."""

    def __init__(self, script, atr=0.0010):
        self.script, self.atr, self.trend = script, atr, 1

    def evaluate(self, candles):
        entry = self.script.get(len(candles) - 1, 0)
        if isinstance(entry, tuple):       # ("trend", -1): flip regime, no entry
            self.trend, entry = entry[1], 0
        elif entry:
            self.trend = entry
        return Signal(entry=entry, trend=self.trend, atr=self.atr)


def flat(n, price=1.1000, start=START):
    return [Candle(start + BAR * i, price, price + 0.0002, price - 0.0002, price)
            for i in range(n)]


def setup(candles, script, tmp_path=None, risk=None, **sim):
    cfg = Config(instruments=["EUR_USD"], lookback=10_000, risk=risk or RiskConfig())
    broker = SimBroker({"EUR_USD": candles}, 10_000, **sim)
    engine = Engine(cfg, broker, Scripted(script), StateStore(tmp_path))
    return engine, broker


def play(engine, broker, candles, upto=None):
    for c in candles[:upto]:
        broker.advance(c.time)
        engine.step(c.time + BAR)


def test_entry_sizes_to_risk_and_attaches_stops():
    candles = flat(10)
    engine, broker = setup(candles, {5: 1}, spread_pips=1.0, slippage_pips=0)
    play(engine, broker, candles)
    (trade,) = broker.open_trades()
    # 0.5% of 10,000 = 50 at risk over a 2*ATR = 20 pip stop -> 25,000 units.
    assert trade.units == 25_000
    assert trade.entry_price == pytest.approx(1.10005)           # filled at the ask
    assert trade.stop_loss == pytest.approx(1.10005 - 0.0020)
    assert trade.take_profit == pytest.approx(1.10005 + 0.0030)


def test_stop_loss_costs_the_configured_risk():
    candles = flat(6) + [Candle(START + BAR * 6, 1.1000, 1.1001, 1.0950, 1.0960)]
    engine, broker = setup(candles, {5: 1}, slippage_pips=0)
    play(engine, broker, candles)
    assert not broker.trades
    (closed,) = broker.closed
    assert closed["reason"] == "stop_loss"
    assert closed["pnl"] == pytest.approx(-50.0)                 # exactly 0.5%
    assert closed["r"] == pytest.approx(-1.0)


def test_gap_through_stop_fills_at_worse_open_price():
    gap = Candle(START + BAR * 6, 1.0900, 1.0905, 1.0890, 1.0900)
    candles = flat(6) + [gap]
    engine, broker = setup(candles, {5: 1}, slippage_pips=0)
    play(engine, broker, candles)
    assert broker.closed[0]["exit"] == pytest.approx(1.0900 - 0.00005)
    assert broker.closed[0]["pnl"] < -50


def test_take_profit_and_short_side():
    drop = Candle(START + BAR * 6, 1.1000, 1.1001, 1.0950, 1.0955)
    candles = flat(6) + [drop]
    engine, broker = setup(candles, {5: -1}, slippage_pips=0)
    play(engine, broker, candles)
    (closed,) = broker.closed
    assert closed["units"] < 0 and closed["reason"] == "take_profit"
    assert closed["pnl"] == pytest.approx(75.0)                  # 3 ATR on 25,000 units


def test_exit_when_trend_flips_and_one_decision_per_bar():
    candles = flat(12)
    engine, broker = setup(candles, {5: 1, 8: ("trend", -1)})
    play(engine, broker, candles, upto=7)
    engine.step(candles[6].time + BAR)        # same bar again: must not re-enter
    assert len(broker.trades) == 1
    play(engine, broker, candles[7:])
    assert not broker.trades and broker.closed[0]["reason"] == "signal"


def test_no_second_position_in_same_instrument():
    candles = flat(12)
    engine, broker = setup(candles, {5: 1, 7: 1, 9: 1})
    play(engine, broker, candles)
    assert len(broker.trades) == 1


def test_kill_switch_flattens_halts_and_survives_restart(tmp_path):
    crash = [Candle(START + BAR * (6 + i), 1.1 - 0.02 * i, 1.1 - 0.02 * i + 0.0002,
                    1.1 - 0.02 * (i + 1), 1.1 - 0.02 * (i + 1)) for i in range(3)]
    candles = flat(6) + crash + flat(5, 1.04, START + BAR * 9)
    # The stop sits 600 pips away (a 5% loss), so the 3% drawdown limit trips first.
    risk = RiskConfig(risk_per_trade=0.05, sl_atr_mult=60, tp_atr_mult=0,
                      max_leverage=30, max_drawdown=0.03)
    engine, broker = setup(candles, {5: 1, 12: 1}, tmp_path, risk=risk)
    play(engine, broker, candles)
    assert engine.state.halted and "drawdown" in engine.state.halt_reason
    assert not broker.trades                    # flattened, and bar 12's signal ignored
    assert len(broker.closed) == 1
    events = [json.loads(l)["event"] for l in (tmp_path / "journal.jsonl").read_text().splitlines()]
    assert events == ["open", "halt", "close"]
    # A restarted engine reads the halt from disk and still refuses to trade.
    restarted = Engine(engine.cfg, broker, Scripted({}), StateStore(tmp_path))
    assert restarted.state.halted


def test_wide_spread_and_weekend_block_entries():
    candles = flat(10)
    engine, broker = setup(candles, {5: 1}, spread_pips=5.0)
    play(engine, broker, candles)
    assert not broker.trades
    # Friday 5 Jan 2024, 20:30 UTC: 1.5h before the close, inside the 2h no-entry window.
    friday = flat(10, start=datetime(2024, 1, 5, 19, 0, tzinfo=timezone.utc))
    engine, broker = setup(friday, {5: 1})
    play(engine, broker, friday)
    assert not broker.trades


def test_stale_signal_after_downtime_is_ignored():
    candles = flat(10)
    engine, broker = setup(candles, {9: 1})
    for c in candles:
        broker.advance(c.time)
    engine.step(candles[-1].time + BAR * 5)    # bot wakes up an hour late
    assert not broker.trades


def test_trailing_stop_only_ratchets_forward():
    up = [Candle(START + BAR * i, 1.1 + 0.001 * i, 1.1 + 0.001 * i + 0.0003,
                 1.1 + 0.001 * i - 0.0001, 1.1 + 0.001 * (i + 1)) for i in range(12)]
    risk = RiskConfig(trail_atr_mult=2.0, tp_atr_mult=0)
    engine, broker = setup(up, {3: 1}, risk=risk)
    stops = []
    for c in up:
        broker.advance(c.time)
        engine.step(c.time + BAR)
        if broker.trades:
            stops.append(broker.trades[0].stop_loss)
    assert len(stops) > 3 and stops == sorted(stops) and stops[-1] > stops[0]


def test_dry_run_sends_no_orders():
    candles = flat(10)
    engine, broker = setup(candles, {5: 1})
    engine.dry_run = True
    play(engine, broker, candles)
    assert not broker.trades and not broker.closed


def test_broker_error_on_one_instrument_does_not_stop_the_cycle():
    data = {"EUR_USD": flat(10), "GBP_USD": flat(10, 1.25)}
    cfg = Config(instruments=["EUR_USD", "GBP_USD"], lookback=10_000)
    broker = SimBroker(data, 10_000)
    real = broker.market_order

    def flaky(instrument, *a, **k):
        if instrument == "EUR_USD":
            raise BrokerError("boom")
        return real(instrument, *a, **k)

    broker.market_order = flaky
    engine = Engine(cfg, broker, Scripted({5: 1}), StateStore(None))
    for c in data["EUR_USD"]:
        broker.advance(c.time)
        engine.step(c.time + BAR)
    assert [t.instrument for t in broker.trades] == ["GBP_USD"]   # and no retry storm


def test_sim_converts_non_account_quote_currency():
    jpy = [Candle(START + BAR * i, 150.0, 150.02, 149.98, 150.0) for i in range(6)]
    broker = SimBroker({"USD_JPY": jpy}, 10_000)
    broker.advance(jpy[0].time)
    assert broker.quote_to_account("USD_JPY") == pytest.approx(1 / 150)
    assert broker.spec("USD_JPY").pip_size == 0.01
    with pytest.raises(BrokerError):
        SimBroker({"EUR_GBP": jpy}, 10_000).quote_to_account("EUR_GBP")


def test_backtest_end_to_end_is_deterministic_and_consistent(tmp_path):
    path = tmp_path / "eurusd.csv"
    save_csv(path, make_candles(3000, seed=7))
    data = {"EUR_USD": load_csv(path)}
    cfg = Config(instruments=["EUR_USD"], strategy_params={"fast": 10, "slow": 30, "adx_min": 15})
    a, b = run_backtest(cfg, data), run_backtest(cfg, data)
    assert a == b and a["trades"] > 5
    pnl = sum(t["pnl"] for t in a["closed_trades"])
    assert a["end_balance"] == pytest.approx(10_000 + pnl, abs=0.01)
    assert 0 <= a["max_drawdown_pct"] < 100
    # No single stop-out may lose much more than the 0.5% risk budget.
    worst = min(t["pnl"] for t in a["closed_trades"])
    assert worst > -0.01 * 10_500
    # Costs matter: a wider spread can only make the result worse.
    assert run_backtest(cfg, data, spread_pips=2.4)["end_balance"] < a["end_balance"]


# --- OANDA adapter against a fake HTTP session ----------------------------
class FakeResponse:
    def __init__(self, payload, status=200):
        self.payload, self.status_code, self.text = payload, status, json.dumps(payload)

    def json(self):
        return self.payload


class FakeSession:
    def __init__(self, routes):
        self.routes, self.headers, self.calls = routes, {}, []

    def request(self, method, url, params=None, json=None, timeout=None):
        self.calls.append((method, url, params, json))
        for (m, suffix), resp in self.routes.items():
            if m == method and url.endswith(suffix):
                return resp(json) if callable(resp) else resp
        return FakeResponse({"errorMessage": "not found"}, 404)


PRICING = FakeResponse({
    "prices": [{"bids": [{"price": "150.000"}], "asks": [{"price": "150.020"}],
                "tradeable": True}],
    "homeConversions": [{"currency": "JPY", "accountGain": "0.00660",
                         "accountLoss": "0.00670"}]})
ROUTES = {
    ("GET", "/summary"): FakeResponse({"account": {
        "NAV": "10250.5", "balance": "10000", "currency": "USD"}}),
    ("GET", "/pricing"): PRICING,
    ("GET", "/accounts/A1/instruments"): FakeResponse({"instruments": [{
        "pipLocation": -2, "displayPrecision": 3, "minimumTradeSize": "1"}]}),
    ("GET", "/candles"): FakeResponse({"candles": [
        {"complete": True, "time": "1704146400.000000000", "volume": 10,
         "mid": {"o": "150.0", "h": "150.2", "l": "149.9", "c": "150.1"}},
        {"complete": False, "time": "1704147300.000000000", "volume": 3,
         "mid": {"o": "150.1", "h": "150.1", "l": "150.0", "c": "150.0"}}]}),
    ("GET", "/openTrades"): FakeResponse({"trades": [{
        "id": "7", "instrument": "USD_JPY", "currentUnits": "-1000", "price": "150.5",
        "unrealizedPL": "3.2", "stopLossOrder": {"price": "151.000"}}]}),
    ("POST", "/orders"): FakeResponse({"orderFillTransaction": {
        "price": "150.021", "tradeOpened": {"tradeID": "8", "units": "1000",
                                            "price": "150.021"}}}, 201),
}


def oanda(routes=ROUTES):
    session = FakeSession(routes)
    return OandaBroker("tok", "A1", session=session), session


def test_oanda_reads_are_parsed():
    broker, session = oanda()
    assert session.headers["Authorization"] == "Bearer tok"
    acct = broker.account()
    assert (acct.equity, acct.balance, acct.currency) == (10250.5, 10000.0, "USD")
    candles = broker.candles("USD_JPY", "M15", 5)
    assert len(candles) == 1 and candles[0].close == 150.1       # incomplete bar dropped
    assert candles[0].time == datetime(2024, 1, 1, 22, 0, tzinfo=timezone.utc)
    q = broker.quote("USD_JPY")
    assert q.spread == pytest.approx(0.02) and q.tradeable
    assert broker.spec("USD_JPY").pip_size == pytest.approx(0.01)
    assert broker.quote_to_account("USD_JPY") == pytest.approx(0.00665)
    (t,) = broker.open_trades()
    assert (t.units, t.stop_loss, t.take_profit, t.direction) == (-1000, 151.0, None, -1)


def test_oanda_order_payload_and_practice_host():
    broker, session = oanda()
    trade = broker.market_order("USD_JPY", 1000, 0.3, 0.45)
    method, url, _, body = session.calls[-1]
    assert url == "https://api-fxpractice.oanda.com/v3/accounts/A1/orders"
    assert body == {"order": {
        "type": "MARKET", "instrument": "USD_JPY", "units": "1000",
        "timeInForce": "FOK", "positionFill": "DEFAULT",
        "stopLossOnFill": {"distance": "0.300", "timeInForce": "GTC"},
        "takeProfitOnFill": {"price": "150.470"}}}
    assert trade.id == "8" and trade.stop_loss == pytest.approx(149.721)


def test_oanda_rejected_order_raises_and_is_not_retried():
    routes = dict(ROUTES)
    routes[("POST", "/orders")] = FakeResponse(
        {"orderCancelTransaction": {"reason": "INSUFFICIENT_MARGIN"}}, 201)
    broker, session = oanda(routes)
    with pytest.raises(BrokerError, match="INSUFFICIENT_MARGIN"):
        broker.market_order("USD_JPY", 1000, 0.3, None)
    routes[("POST", "/orders")] = FakeResponse({"errorMessage": "down"}, 503)
    broker, session = oanda(routes)
    with pytest.raises(BrokerError, match="503"):
        broker.market_order("USD_JPY", 1000, 0.3, None)
    assert sum(1 for c in session.calls if c[0] == "POST") == 1
