"""OANDA v20 REST adapter (https://developer.oanda.com/rest-live-v20/introduction/)."""
from __future__ import annotations

import time
from datetime import datetime, timezone

import requests

from ..models import Account, Candle, InstrumentSpec, Quote, Trade
from .base import Broker, BrokerError

HOSTS = {
    "practice": "https://api-fxpractice.oanda.com",
    "live": "https://api-fxtrade.oanda.com",
}


class OandaBroker(Broker):
    def __init__(self, token: str, account_id: str, environment: str = "practice",
                 timeout: float = 15.0, session: requests.Session | None = None):
        self.base = f"{HOSTS[environment]}/v3"
        self.account_id = account_id
        self.timeout = timeout
        self.http = session or requests.Session()
        self.http.headers.update({
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept-Datetime-Format": "UNIX",
        })
        self._specs: dict[str, InstrumentSpec] = {}
        self._currency: str | None = None

    # --- transport --------------------------------------------------------
    def _request(self, method: str, path: str, *, params=None, body=None) -> dict:
        # Reads are retried; writes are not, because a retried order whose first
        # attempt actually reached the broker would open a second position.
        attempts = 3 if method == "GET" else 1
        for attempt in range(attempts):
            try:
                resp = self.http.request(method, self.base + path, params=params,
                                         json=body, timeout=self.timeout)
            except requests.RequestException as exc:
                error = f"{method} {path}: {exc}"
            else:
                if resp.status_code < 400:
                    return resp.json()
                error = f"{method} {path}: HTTP {resp.status_code} {resp.text[:300]}"
                if resp.status_code < 500 and resp.status_code != 429:
                    break  # our request is wrong; retrying will not help
            if attempt < attempts - 1:
                time.sleep(2 ** attempt)
        raise BrokerError(error)

    def _acct(self, suffix: str) -> str:
        return f"/accounts/{self.account_id}{suffix}"

    def _fmt(self, instrument: str, price: float) -> str:
        return f"{price:.{self.spec(instrument).precision}f}"

    # --- reads ------------------------------------------------------------
    def account(self) -> Account:
        a = self._request("GET", self._acct("/summary"))["account"]
        self._currency = a["currency"]
        return Account(equity=float(a["NAV"]), balance=float(a["balance"]),
                       currency=a["currency"])

    def candles(self, instrument, granularity, count, start: datetime | None = None,
                include_incomplete: bool = False) -> list[Candle]:
        params = {"granularity": granularity, "count": count, "price": "M"}
        if start is not None:
            params["from"] = f"{start.timestamp():.0f}"
        data = self._request("GET", f"/instruments/{instrument}/candles", params=params)
        return [
            Candle(time=datetime.fromtimestamp(float(c["time"]), tz=timezone.utc),
                   open=float(c["mid"]["o"]), high=float(c["mid"]["h"]),
                   low=float(c["mid"]["l"]), close=float(c["mid"]["c"]),
                   volume=float(c.get("volume", 0)))
            for c in data["candles"] if c["complete"] or include_incomplete
        ]

    def _pricing(self, instrument: str) -> dict:
        return self._request("GET", self._acct("/pricing"), params={
            "instruments": instrument, "includeHomeConversions": "true"})

    def quote(self, instrument: str) -> Quote:
        p = self._pricing(instrument)["prices"][0]
        return Quote(bid=float(p["bids"][0]["price"]), ask=float(p["asks"][0]["price"]),
                     tradeable=bool(p.get("tradeable", True)))

    def quote_to_account(self, instrument: str) -> float:
        quote_ccy = instrument.split("_")[1]
        if self._currency is None:
            self.account()
        if quote_ccy == self._currency:
            return 1.0
        for conv in self._pricing(instrument).get("homeConversions", []):
            if conv["currency"] == quote_ccy:
                return (float(conv["accountGain"]) + float(conv["accountLoss"])) / 2
        raise BrokerError(f"no home conversion for {quote_ccy} in pricing response")

    def spec(self, instrument: str) -> InstrumentSpec:
        if instrument not in self._specs:
            data = self._request("GET", self._acct("/instruments"),
                                 params={"instruments": instrument})
            i = data["instruments"][0]
            self._specs[instrument] = InstrumentSpec(
                pip_size=10 ** int(i["pipLocation"]),
                precision=int(i["displayPrecision"]),
                min_units=max(1, int(float(i["minimumTradeSize"]))))
        return self._specs[instrument]

    def open_trades(self) -> list[Trade]:
        def price(order):
            return float(order["price"]) if order and "price" in order else None
        return [
            Trade(id=t["id"], instrument=t["instrument"],
                  units=int(float(t["currentUnits"])), entry_price=float(t["price"]),
                  stop_loss=price(t.get("stopLossOrder")),
                  take_profit=price(t.get("takeProfitOrder")),
                  unrealized_pl=float(t.get("unrealizedPL", 0)))
            for t in self._request("GET", self._acct("/openTrades"))["trades"]
        ]

    # --- writes -----------------------------------------------------------
    def market_order(self, instrument, units, sl_distance, tp_distance=None):
        q = self.quote(instrument)
        side = 1 if units > 0 else -1
        ref = q.ask if side > 0 else q.bid
        order = {
            "type": "MARKET", "instrument": instrument, "units": str(units),
            "timeInForce": "FOK", "positionFill": "DEFAULT",
            # Distance, not price: the stop sits exactly sl_distance from the fill.
            "stopLossOnFill": {"distance": self._fmt(instrument, sl_distance),
                               "timeInForce": "GTC"},
        }
        if tp_distance:
            order["takeProfitOnFill"] = {
                "price": self._fmt(instrument, ref + side * tp_distance)}
        data = self._request("POST", self._acct("/orders"), body={"order": order})
        fill = data.get("orderFillTransaction")
        if not fill or "tradeOpened" not in fill:
            reason = data.get("orderCancelTransaction", {}).get("reason", "no fill")
            raise BrokerError(f"order for {instrument} not filled: {reason}")
        opened = fill["tradeOpened"]
        price = float(opened.get("price", fill.get("price", ref)))
        return Trade(id=opened["tradeID"], instrument=instrument,
                     units=int(float(opened["units"])), entry_price=price,
                     stop_loss=price - side * sl_distance,
                     take_profit=ref + side * tp_distance if tp_distance else None)

    def close_trade(self, trade: Trade) -> None:
        self._request("PUT", self._acct(f"/trades/{trade.id}/close"))

    def modify_stop(self, trade: Trade, price: float) -> None:
        self._request("PUT", self._acct(f"/trades/{trade.id}/orders"), body={
            "stopLoss": {"price": self._fmt(trade.instrument, price),
                         "timeInForce": "GTC"}})
