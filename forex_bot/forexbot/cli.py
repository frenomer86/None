"""Command line: run | backtest | download | status | reset-halt."""
from __future__ import annotations

import argparse
import csv
import json
import logging
import os
import sys
from datetime import datetime, timedelta, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path

from .backtest import load_csv, run_backtest, save_csv
from .broker.oanda import OandaBroker
from .config import load_config
from .engine import Engine
from .models import GRANULARITY_SECONDS
from .state import StateStore
from .strategy import build_strategy


def _logging(state_dir: str | None, level=logging.INFO) -> None:
    handlers: list[logging.Handler] = [logging.StreamHandler()]
    if state_dir:
        Path(state_dir).mkdir(parents=True, exist_ok=True)
        handlers.append(RotatingFileHandler(
            Path(state_dir) / "forexbot.log", maxBytes=5_000_000, backupCount=5))
    logging.basicConfig(level=level, handlers=handlers,
                        format="%(asctime)s %(levelname)s %(message)s")


def _oanda(cfg) -> OandaBroker:
    token, account = os.environ.get("OANDA_API_TOKEN"), os.environ.get("OANDA_ACCOUNT_ID")
    if not token or not account:
        sys.exit("Set the OANDA_API_TOKEN and OANDA_ACCOUNT_ID environment variables.")
    return OandaBroker(token, account, cfg.environment)


def cmd_run(args) -> None:
    cfg = load_config(args.config)
    if cfg.environment == "live" and not args.live:
        sys.exit("Config says environment: live. Pass --live to confirm trading real money.")
    if args.live and cfg.environment != "live":
        sys.exit("--live given but the config says environment: practice.")
    _logging(cfg.state_dir)
    engine = Engine(cfg, _oanda(cfg), build_strategy(cfg.strategy, cfg.strategy_params),
                    StateStore(cfg.state_dir), dry_run=args.dry_run)
    engine.run(once=args.once)


def cmd_backtest(args) -> None:
    cfg = load_config(args.config)
    logging.basicConfig(level=logging.INFO if args.verbose else logging.CRITICAL + 1)
    data = {}
    for item in args.data:
        inst, _, path = item.partition("=")
        if not path:
            sys.exit(f"--data expects INSTRUMENT=file.csv, got {item!r}")
        data[inst] = load_csv(path)
    result = run_backtest(cfg, data, args.balance, args.spread_pips, args.slippage_pips)
    trades = result.pop("closed_trades")
    if args.trades_csv and trades:
        with open(args.trades_csv, "w", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(trades[0]))
            writer.writeheader()
            writer.writerows(trades)
    print(json.dumps(result, indent=2))


def cmd_download(args) -> None:
    cfg = load_config(args.config)
    broker = _oanda(cfg)
    step = timedelta(seconds=GRANULARITY_SECONDS[cfg.granularity])
    start = datetime.now(timezone.utc) - timedelta(days=args.days)
    candles = []
    while start < datetime.now(timezone.utc):
        batch = broker.candles(args.instrument, cfg.granularity, 5000, start=start)
        batch = [c for c in batch if not candles or c.time > candles[-1].time]
        if not batch:
            break
        candles.extend(batch)
        start = batch[-1].time + step
    save_csv(args.out, candles)
    print(f"wrote {len(candles)} {cfg.granularity} candles to {args.out}")


def cmd_status(args) -> None:
    cfg = load_config(args.config)
    store = StateStore(cfg.state_dir)
    print("state:", json.dumps(store.load().__dict__, indent=2))
    hb = Path(cfg.state_dir) / "heartbeat"
    print("last heartbeat:", hb.read_text() if hb.exists() else "never")
    if os.environ.get("OANDA_API_TOKEN"):
        broker = _oanda(cfg)
        print("account:", broker.account())
        for t in broker.open_trades():
            print("trade:", t)


def cmd_reset_halt(args) -> None:
    cfg = load_config(args.config)
    store = StateStore(cfg.state_dir)
    state = store.load()
    if not state.halted:
        print("not halted")
        return
    print(f"clearing halt: {state.halt_reason}")
    # Restart drawdown tracking from here, otherwise the switch re-trips at once.
    state.halted, state.halt_reason, state.peak_equity = False, "", 0.0
    store.save(state)
    store.journal("halt_reset")


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="forexbot", description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)

    def add(name, func, help_):
        sp = sub.add_parser(name, help=help_)
        sp.add_argument("--config", default="config.yaml")
        sp.set_defaults(func=func)
        return sp

    run = add("run", cmd_run, "trade continuously")
    run.add_argument("--live", action="store_true", help="confirm real-money trading")
    run.add_argument("--dry-run", action="store_true", help="log decisions, send no orders")
    run.add_argument("--once", action="store_true", help="run a single cycle and exit")

    bt = add("backtest", cmd_backtest, "replay historical candles")
    bt.add_argument("--data", nargs="+", required=True, metavar="INSTRUMENT=CSV")
    bt.add_argument("--balance", type=float, default=10_000.0)
    bt.add_argument("--spread-pips", type=float, default=1.0)
    bt.add_argument("--slippage-pips", type=float, default=0.2)
    bt.add_argument("--trades-csv", help="write every closed trade to this file")
    bt.add_argument("--verbose", action="store_true")

    dl = add("download", cmd_download, "save OANDA history to CSV for backtests")
    dl.add_argument("--instrument", required=True)
    dl.add_argument("--days", type=int, default=365)
    dl.add_argument("--out", required=True)

    add("status", cmd_status, "show bot state, account and open trades")
    add("reset-halt", cmd_reset_halt, "clear the kill switch after a drawdown halt")

    args = p.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
