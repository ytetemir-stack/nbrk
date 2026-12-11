"""Official exchange rates of the National Bank of Kazakhstan (nationalbank.kz).

>>> import nbrk
>>> nbrk.rate("USD").value          # doctest: +SKIP
Decimal('512.34')
>>> nbrk.convert(100, "USD", "EUR")  # doctest: +SKIP
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from ._client import Client, today
from ._models import NBRKError, Rate, Rates
from ._parse import parse_rates

__version__ = "0.1.0"
__all__ = [
    "Client",
    "NBRKError",
    "Rate",
    "Rates",
    "aconvert",
    "alatest",
    "arate",
    "arates",
    "convert",
    "latest",
    "parse_rates",
    "rate",
    "rates",
    "today",
]

_default = Client()

_On = date | datetime | str | None


def rates(on: _On = None) -> Rates:
    """Rates set for exactly ``on`` (default: today). May be empty on weekends."""
    return _default.rates(on)


def latest(on: _On = None, max_days_back: int = 7) -> Rates:
    """Rates for ``on`` or the closest earlier date that has them."""
    return _default.latest(on, max_days_back)


def rate(code: str, on: _On = None) -> Rate:
    """Latest rate of one currency on or before ``on``."""
    return _default.rate(code, on)


def convert(amount: Decimal | int | float | str, src: str, dst: str = "KZT", on: _On = None) -> Decimal:
    """Convert ``amount`` from ``src`` to ``dst`` at the official rate."""
    return _default.convert(amount, src, dst, on)


async def arates(on: _On = None) -> Rates:
    return await _default.arates(on)


async def alatest(on: _On = None, max_days_back: int = 7) -> Rates:
    return await _default.alatest(on, max_days_back)


async def arate(code: str, on: _On = None) -> Rate:
    return await _default.arate(code, on)


async def aconvert(amount: Decimal | int | float | str, src: str, dst: str = "KZT", on: _On = None) -> Decimal:
    return await _default.aconvert(amount, src, dst, on)
