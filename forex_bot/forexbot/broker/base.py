"""Broker interface. The engine only talks to this, so live trading and
backtesting run exactly the same decision code."""
from __future__ import annotations

from abc import ABC, abstractmethod

from ..models import Account, Candle, InstrumentSpec, Quote, Trade


class BrokerError(Exception):
    """A broker call failed; the engine logs it and retries on the next cycle."""


class Broker(ABC):
    @abstractmethod
    def account(self) -> Account: ...

    @abstractmethod
    def candles(self, instrument: str, granularity: str, count: int) -> list[Candle]:
        """Most recent *completed* candles, oldest first."""

    @abstractmethod
    def quote(self, instrument: str) -> Quote: ...

    @abstractmethod
    def spec(self, instrument: str) -> InstrumentSpec: ...

    @abstractmethod
    def quote_to_account(self, instrument: str) -> float:
        """Value of 1 unit of the instrument's quote currency in account currency."""

    @abstractmethod
    def open_trades(self) -> list[Trade]: ...

    @abstractmethod
    def market_order(self, instrument: str, units: int, sl_distance: float,
                     tp_distance: float | None) -> Trade | None:
        """Open a position with a stop-loss (and optional take-profit) attached
        at the broker, so protection survives the bot being offline."""

    @abstractmethod
    def close_trade(self, trade: Trade) -> None: ...

    @abstractmethod
    def modify_stop(self, trade: Trade, price: float) -> None: ...
