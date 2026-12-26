"""Simulated broker that replays historical candles. Used for backtests."""
from __future__ import annotations

from datetime import datetime

from ..models import Account, Candle, InstrumentSpec, Quote, Trade
from .base import Broker, BrokerError


class SimBroker(Broker):
    """Candles are treated as mid prices; a fixed spread and slippage are
    applied to every fill. Stops and targets are checked against each bar's
    high/low; when both are touched in one bar the stop is assumed to fill
    first, and a bar that opens beyond a stop fills at the (worse) open."""

    def __init__(self, data: dict[str, list[Candle]], balance: float = 10_000.0,
                 currency: str = "USD", spread_pips: float = 1.0,
                 slippage_pips: float = 0.2):
        self.data = data
        self.cursor = {inst: -1 for inst in data}  # index of last completed bar
        self.balance = balance
        self.currency = currency
        self.spread_pips, self.slippage_pips = spread_pips, slippage_pips
        self.trades: list[Trade] = []
        self.closed: list[dict] = []
        self._risk: dict[str, float] = {}  # trade id -> initial risk in account ccy
        self._next_id = 1
        self.now: datetime | None = None

    # --- replay -----------------------------------------------------------
    def advance(self, time: datetime) -> None:
        """Complete every bar that opens at `time` and apply stops/targets."""
        self.now = time
        for inst, bars in self.data.items():
            nxt = self.cursor[inst] + 1
            if nxt < len(bars) and bars[nxt].time == time:
                self.cursor[inst] = nxt
                self._check_exits(inst, bars[nxt])

    def _check_exits(self, inst: str, bar: Candle) -> None:
        half = self._half_spread(inst)
        for t in [t for t in self.trades if t.instrument == inst]:
            # Longs exit on the bid, shorts on the ask.
            adj = -half if t.units > 0 else half
            o, h, l = bar.open + adj, bar.high + adj, bar.low + adj
            if t.units > 0:
                if t.stop_loss is not None and l <= t.stop_loss:
                    self._close(t, min(o, t.stop_loss), "stop_loss")
                elif t.take_profit is not None and h >= t.take_profit:
                    self._close(t, max(o, t.take_profit), "take_profit")
            else:
                if t.stop_loss is not None and h >= t.stop_loss:
                    self._close(t, max(o, t.stop_loss), "stop_loss")
                elif t.take_profit is not None and l <= t.take_profit:
                    self._close(t, min(o, t.take_profit), "take_profit")

    def _close(self, trade: Trade, price: float, reason: str) -> None:
        pnl = (price - trade.entry_price) * trade.units * self.quote_to_account(trade.instrument)
        self.balance += pnl
        self.trades.remove(trade)
        risk = self._risk.pop(trade.id, 0.0)
        self.closed.append({
            "id": trade.id, "instrument": trade.instrument, "units": trade.units,
            "entry": trade.entry_price, "exit": price, "pnl": pnl,
            "r": pnl / risk if risk else 0.0, "reason": reason,
            "closed_at": self.now.isoformat() if self.now else "",
        })

    # --- prices -----------------------------------------------------------
    def _last(self, inst: str) -> Candle:
        if inst not in self.data or self.cursor[inst] < 0:
            raise BrokerError(f"no price data yet for {inst}")
        return self.data[inst][self.cursor[inst]]

    def _half_spread(self, inst: str) -> float:
        return self.spread_pips * self.spec(inst).pip_size / 2

    def spec(self, instrument: str) -> InstrumentSpec:
        jpy = instrument.endswith("_JPY")
        return InstrumentSpec(pip_size=0.01 if jpy else 0.0001, precision=3 if jpy else 5)

    def quote(self, instrument: str) -> Quote:
        mid, half = self._last(instrument).close, self._half_spread(instrument)
        return Quote(bid=mid - half, ask=mid + half)

    def candles(self, instrument: str, granularity: str, count: int) -> list[Candle]:
        end = self.cursor[instrument] + 1
        return self.data[instrument][max(0, end - count):end]

    def quote_to_account(self, instrument: str) -> float:
        base, quote = instrument.split("_")
        if quote == self.currency:
            return 1.0
        if base == self.currency:
            return 1.0 / self._last(instrument).close
        if f"{quote}_{self.currency}" in self.data:
            return self._last(f"{quote}_{self.currency}").close
        if f"{self.currency}_{quote}" in self.data:
            return 1.0 / self._last(f"{self.currency}_{quote}").close
        raise BrokerError(
            f"cannot convert {quote} to {self.currency}: also load "
            f"{quote}_{self.currency} or {self.currency}_{quote} data")

    # --- account and orders -----------------------------------------------
    def _unrealized(self, t: Trade) -> float:
        q = self.quote(t.instrument)
        price = q.bid if t.units > 0 else q.ask
        return (price - t.entry_price) * t.units * self.quote_to_account(t.instrument)

    def account(self) -> Account:
        equity = self.balance + sum(self._unrealized(t) for t in self.trades)
        return Account(equity=equity, balance=self.balance, currency=self.currency)

    def open_trades(self) -> list[Trade]:
        for t in self.trades:
            t.unrealized_pl = self._unrealized(t)
        return list(self.trades)

    def market_order(self, instrument, units, sl_distance, tp_distance=None):
        q = self.quote(instrument)
        side = 1 if units > 0 else -1
        slip = self.slippage_pips * self.spec(instrument).pip_size
        price = (q.ask if side > 0 else q.bid) + side * slip
        trade = Trade(
            id=str(self._next_id), instrument=instrument, units=units, entry_price=price,
            stop_loss=price - side * sl_distance,
            take_profit=price + side * tp_distance if tp_distance else None)
        self._next_id += 1
        self._risk[trade.id] = sl_distance * abs(units) * self.quote_to_account(instrument)
        self.trades.append(trade)
        return trade

    def close_trade(self, trade: Trade) -> None:
        q = self.quote(trade.instrument)
        self._close(trade, q.bid if trade.units > 0 else q.ask, "signal")

    def modify_stop(self, trade: Trade, price: float) -> None:
        trade.stop_loss = price
