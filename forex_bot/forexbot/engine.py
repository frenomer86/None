"""The trading engine: one decision pass per closed candle, forever."""
from __future__ import annotations

import logging
import signal
import threading
from datetime import datetime, timedelta, timezone

from .broker import Broker, BrokerError
from .config import Config
from .market_hours import is_market_open, time_to_weekend_close
from .models import GRANULARITY_SECONDS, Account, Signal, Trade
from .risk import RiskManager
from .state import StateStore
from .strategy import Strategy

log = logging.getLogger("forexbot")


class Engine:
    def __init__(self, cfg: Config, broker: Broker, strategy: Strategy,
                 store: StateStore, dry_run: bool = False):
        self.cfg, self.broker, self.strategy, self.store = cfg, broker, strategy, store
        self.dry_run = dry_run
        self.state = store.load()
        self.risk = RiskManager(cfg.risk, self.state)
        self.bar = timedelta(seconds=GRANULARITY_SECONDS[cfg.granularity])
        self._stop = threading.Event()

    # --- one pass ---------------------------------------------------------
    def step(self, now: datetime) -> None:
        """Check risk limits, then act on any instrument with a new closed candle."""
        acct = self.broker.account()
        kill = self.risk.update(acct.equity, now)
        trades = [t for t in self.broker.open_trades()
                  if t.instrument in self.cfg.instruments]

        if kill and not self.state.halted:
            self._halt(kill, trades, now)
        if self.state.halted:
            self.store.save(self.state)
            return

        to_weekend = time_to_weekend_close(now)
        if self.cfg.risk.flatten_before_weekend and trades and \
                timedelta(0) < to_weekend <= max(self.bar, timedelta(minutes=30)):
            log.info("flattening %d trade(s) before the weekend", len(trades))
            for t in trades:
                self._close(t, "weekend", now)
            trades = []

        for inst in self.cfg.instruments:
            try:
                self._process(inst, acct, trades, now, to_weekend)
            except BrokerError as exc:
                log.error("%s: %s", inst, exc)
                self.store.journal("error", now, instrument=inst, error=str(exc))
        self.store.save(self.state)

    def _process(self, inst: str, acct: Account, trades: list[Trade],
                 now: datetime, to_weekend: timedelta) -> None:
        candles = self.broker.candles(inst, self.cfg.granularity, self.cfg.lookback)
        if not candles:
            return
        bar_time = candles[-1].time.isoformat()
        if self.state.last_bar.get(inst) == bar_time:
            return  # nothing new since the last pass
        # Mark the bar handled *before* trading: if an order call fails midway,
        # missing one entry is far cheaper than sending the order twice.
        self.state.last_bar[inst] = bar_time

        sig = self.strategy.evaluate(candles)
        if sig is None:
            return
        held = [t for t in trades if t.instrument == inst]
        for t in held:
            if t.direction != sig.trend:
                self._close(t, "trend flipped", now)
                trades.remove(t)
            elif self.cfg.risk.trail_atr_mult > 0:
                self._trail(t, candles[-1].close, sig)
        if sig.entry and not any(t.instrument == inst for t in trades):
            # A signal from an old candle (after downtime or the weekend gap)
            # is stale; only act when the candle has just closed.
            if now - (candles[-1].time + self.bar) > self.bar:
                log.info("%s: ignoring stale signal from %s", inst, bar_time)
                return
            trade = self._enter(inst, sig, acct, len(trades), now, to_weekend)
            if trade:
                trades.append(trade)

    def _enter(self, inst: str, sig: Signal, acct: Account, open_count: int,
               now: datetime, to_weekend: timedelta) -> Trade | None:
        r = self.cfg.risk
        side = "long" if sig.entry > 0 else "short"

        def skip(reason: str) -> None:
            log.info("%s: %s signal skipped: %s", inst, side, reason)
            self.store.journal("skip", now, instrument=inst, side=side, reason=reason)

        block = self.risk.entry_block(acct.equity, open_count)
        if block:
            return skip(block)
        if to_weekend <= timedelta(hours=r.no_entry_hours_before_weekend):
            return skip("too close to the weekend close")
        quote, spec = self.broker.quote(inst), self.broker.spec(inst)
        if not quote.tradeable:
            return skip("instrument not tradeable")
        spread_pips = quote.spread / spec.pip_size
        if spread_pips > r.max_spread_pips:
            return skip(f"spread {spread_pips:.1f} pips above limit")
        sl = sig.atr * r.sl_atr_mult
        tp = sig.atr * r.tp_atr_mult or None
        if sl < 3 * quote.spread:
            return skip("stop distance too small relative to spread")
        units = self.risk.position_size(
            acct.equity, sl, quote.mid, self.broker.quote_to_account(inst), spec)
        if units == 0:
            return skip("position size below broker minimum")

        units *= sig.entry
        log.info("%s: %s %d units, stop %.5f away, target %s", inst, side, abs(units),
                 sl, f"{tp:.5f} away" if tp else "none")
        if self.dry_run:
            return None
        trade = self.broker.market_order(inst, units, sl, tp)
        if trade:
            self.store.journal("open", now, instrument=inst, trade_id=trade.id,
                               units=trade.units, price=trade.entry_price,
                               stop_loss=trade.stop_loss, take_profit=trade.take_profit)
        return trade

    def _trail(self, trade: Trade, close: float, sig: Signal) -> None:
        """Ratchet the stop behind price; it never moves away from price."""
        spec = self.broker.spec(trade.instrument)
        new = close - trade.direction * sig.atr * self.cfg.risk.trail_atr_mult
        improved = trade.stop_loss is None or \
            (new - trade.stop_loss) * trade.direction >= spec.pip_size
        if improved:
            log.info("%s: trailing stop of trade %s to %.5f", trade.instrument, trade.id, new)
            if not self.dry_run:
                self.broker.modify_stop(trade, new)

    def _close(self, trade: Trade, reason: str, now: datetime) -> None:
        log.info("%s: closing trade %s (%s), unrealised P/L %.2f",
                 trade.instrument, trade.id, reason, trade.unrealized_pl)
        if self.dry_run:
            return
        self.broker.close_trade(trade)
        self.store.journal("close", now, instrument=trade.instrument, trade_id=trade.id,
                           reason=reason, unrealized_pl=trade.unrealized_pl)

    def _halt(self, reason: str, trades: list[Trade], now: datetime) -> None:
        """Kill switch: flatten everything and stop until a human resets it."""
        log.critical("KILL SWITCH: %s. Closing all trades and halting.", reason)
        self.state.halted, self.state.halt_reason = True, reason
        self.store.save(self.state)
        self.store.journal("halt", now, reason=reason)
        for t in list(trades):
            try:
                self._close(t, "kill switch", now)
                trades.remove(t)
            except BrokerError as exc:
                log.critical("could not close trade %s: %s", t.id, exc)

    # --- run forever ------------------------------------------------------
    def stop(self, *_) -> None:
        self._stop.set()

    def run(self, once: bool = False) -> None:
        if threading.current_thread() is threading.main_thread():
            signal.signal(signal.SIGTERM, self.stop)
            signal.signal(signal.SIGINT, self.stop)
        log.info("started: %s %s on %s%s", ", ".join(self.cfg.instruments),
                 self.cfg.granularity, self.cfg.environment,
                 " (DRY RUN, no orders sent)" if self.dry_run else "")
        failures, was_open, halt_logged = 0, None, False
        while not self._stop.is_set():
            now = datetime.now(timezone.utc)
            try:
                open_now = is_market_open(now)
                if open_now != was_open:
                    log.info("market is %s", "open" if open_now else "closed, waiting")
                    was_open = open_now
                if open_now:
                    self.step(now)
                    if self.state.halted and not halt_logged:
                        log.warning("halted (%s); run 'reset-halt' and restart to resume",
                                    self.state.halt_reason)
                        halt_logged = True
                self.store.heartbeat()
                failures = 0
            except Exception:  # never let one bad cycle kill a 24/7 process
                failures += 1
                log.exception("cycle failed (%d in a row)", failures)
            if once:
                break
            delay = self.cfg.poll_seconds if failures == 0 else \
                min(self.cfg.poll_seconds * 2 ** failures, 300)
            if not is_market_open(now):
                delay = max(delay, 60)
            self._stop.wait(delay)
        log.info("stopped; open positions keep their broker-side stops")
