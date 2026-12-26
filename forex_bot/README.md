# forexbot

An autonomous forex trading bot that runs unattended around the clock. It
trades through OANDA's v20 API, on a free demo account by default.

> **Risk warning.** Most retail forex accounts lose money. Nothing here is a
> profitable strategy by guarantee or by evidence: the bundled strategy is a
> plain trend-following example, and it has not been validated on real market
> data. Run it on a demo account, backtest it on real history, and only then
> decide whether to put real money behind it. You are responsible for every
> trade it places.

## What it does

Every time a candle closes on each configured pair, the bot:

1. Checks account-level limits (daily loss, drawdown from peak).
2. Asks the strategy for a signal (default: 20/50 EMA crossover, filtered by ADX).
3. Closes any position that is against the current trend.
4. On an entry signal, sizes the position so that hitting the stop loses a fixed
   fraction of equity (default 0.5%), then sends a market order with the
   stop-loss and take-profit attached **at the broker**.

Because stops live at the broker, open positions stay protected if the bot, the
server or the network goes down.

### Safety limits

| Limit | Default | Effect |
|---|---|---|
| `risk_per_trade` | 0.5% | Loss if a single stop is hit |
| `max_open_trades` | 3 | Cap on simultaneous positions (one per pair) |
| `max_daily_loss` | 2% | No new entries until the next trading day |
| `max_drawdown` | 10% | Kill switch: close everything and halt until `reset-halt` |
| `max_leverage` | 5x | Cap on position notional |
| `max_spread_pips` | 2.5 | Skip entries when the spread is wide (news, rollover) |
| Weekend | 2h | No entries shortly before Friday's close; optional flatten |

It also ignores stale signals after downtime, never retries an order request
(to avoid double positions), and refuses to trade a live account unless both
the config and the `--live` flag say so.

## Quick start (demo account)

1. Open a free practice account at OANDA, create an API token, and note the
   account ID (`101-...`).
2. Install and configure:

   ```bash
   cd forex_bot
   python -m venv .venv && source .venv/bin/activate
   pip install -e ".[dev]"
   cp config.example.yaml config.yaml
   export OANDA_API_TOKEN=...  OANDA_ACCOUNT_ID=...
   ```
3. Try it without sending orders, then for real on the demo account:

   ```bash
   forexbot run --dry-run     # logs what it would do
   forexbot run               # trades the practice account
   forexbot status            # state, account, open trades
   ```

## Backtesting

The backtester replays candles through the same engine code that trades live.

```bash
forexbot download --instrument EUR_USD --days 730 --out eurusd.csv
forexbot backtest --data EUR_USD=eurusd.csv --spread-pips 1.0 --trades-csv trades.csv
```

Any CSV with `time,open,high,low,close` columns works. Fills include spread and
slippage; when a bar touches both stop and target, the stop is assumed to fill
first. Pairs whose quote currency is not USD (e.g. `EUR_GBP`) also need the
conversion pair's data loaded. Backtests on a USD account only.

## Running 24/7

The process loops forever, sleeps through the weekend close (Friday 17:00 to
Sunday 17:00 New York), backs off and retries after errors, and persists its
state in `state/` so a restart resumes with the same risk bookkeeping. To keep
it up, run it on an always-on machine (a small VPS is enough) under a supervisor:

- **Docker:** `cp .env.example .env`, fill it in, then `docker compose up -d`.
- **systemd:** see `deploy/forexbot.service` (`Restart=always`).

Monitor `state/forexbot.log`, `state/journal.jsonl` (every order, close, skip
and halt) and `state/heartbeat` (updated each cycle; alert if it goes stale).

After a kill-switch halt, investigate, then `forexbot reset-halt` and restart.

## Going live

Set `environment: live` in `config.yaml`, use live credentials, and start with
`forexbot run --live`. Use a dedicated (sub-)account: the bot manages every
trade on its configured pairs, including ones you open by hand.

## Customising the strategy

Subclass `Strategy` in `forexbot/strategy.py`, return a `Signal(entry, trend,
atr)` from `evaluate()`, register it in `STRATEGIES`, and select it with
`strategy:` in the config. Sizing, stops and risk limits apply automatically.

## Tests

```bash
pytest
```

The OANDA adapter is tested against a fake HTTP layer built from OANDA's
documented request and response formats; it has not yet been run against
OANDA's servers. Do a `--dry-run` and a demo-account session first.
