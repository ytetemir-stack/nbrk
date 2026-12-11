"""HTTP client for the National Bank of Kazakhstan feed."""

from __future__ import annotations

import asyncio
import threading
import urllib.error
import urllib.request
from collections.abc import Callable
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from ._models import NBRKError, Rate, Rates
from ._parse import parse_rates

FEED_URL = "https://nationalbank.kz/rss/get_rates.cfm?fdate={d:%d.%m.%Y}"
ALMATY = timezone(timedelta(hours=5))  # Kazakhstan has used a single UTC+5 zone since 2024

Fetcher = Callable[[str, float], bytes]


def today() -> date:
    """Today's date in Kazakhstan."""
    return datetime.now(ALMATY).date()


def _urllib_fetch(url: str, timeout: float) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "nbrk-python"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise NBRKError(f"Could not reach the National Bank: {e}") from e


def _as_date(on: date | datetime | str | None) -> date:
    if on is None:
        return today()
    if isinstance(on, datetime):
        return on.date()
    if isinstance(on, date):
        return on
    for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
        try:
            return datetime.strptime(on.strip(), fmt).date()
        except ValueError:
            pass
    raise ValueError(f"Unrecognised date {on!r}; use YYYY-MM-DD or DD.MM.YYYY")


class Client:
    """Fetches official KZT rates. Thread-safe; results are cached in memory.

    Published rates never change, so every non-empty result is cached for the
    lifetime of the client.
    """

    def __init__(self, timeout: float = 20.0, fetch: Fetcher | None = None) -> None:
        self.timeout = timeout
        self._fetch = fetch or _urllib_fetch
        self._cache: dict[date, Rates] = {}
        self._lock = threading.Lock()

    # --- sync -----------------------------------------------------------
    def rates(self, on: date | datetime | str | None = None) -> Rates:
        """Rates set for exactly ``on`` (default: today). May be empty."""
        d = _as_date(on)
        with self._lock:
            if d in self._cache:
                return self._cache[d]
        result = parse_rates(self._fetch(FEED_URL.format(d=d), self.timeout), d)
        if result.rates:
            with self._lock:
                self._cache[d] = result
        return result

    def latest(self, on: date | datetime | str | None = None, max_days_back: int = 7) -> Rates:
        """Rates for ``on`` or, if none are set yet, the closest earlier date."""
        d = _as_date(on)
        for back in range(max_days_back + 1):
            r = self.rates(d - timedelta(days=back))
            if r.rates:
                return r
        raise NBRKError(f"No rates published in the {max_days_back} days before {d:%d.%m.%Y}")

    def rate(self, code: str, on: date | datetime | str | None = None) -> Rate:
        """Latest rate of one currency on or before ``on``."""
        return self.latest(on)[code]

    def convert(
        self,
        amount: Decimal | int | float | str,
        src: str,
        dst: str = "KZT",
        on: date | datetime | str | None = None,
    ) -> Decimal:
        """Convert ``amount`` between two currencies (either may be ``KZT``)."""
        return self.latest(on).convert(amount, src, dst)

    # --- async ----------------------------------------------------------
    async def arates(self, on: date | datetime | str | None = None) -> Rates:
        return await asyncio.to_thread(self.rates, on)

    async def alatest(self, on: date | datetime | str | None = None, max_days_back: int = 7) -> Rates:
        return await asyncio.to_thread(self.latest, on, max_days_back)

    async def arate(self, code: str, on: date | datetime | str | None = None) -> Rate:
        return await asyncio.to_thread(self.rate, code, on)

    async def aconvert(
        self,
        amount: Decimal | int | float | str,
        src: str,
        dst: str = "KZT",
        on: date | datetime | str | None = None,
    ) -> Decimal:
        return await asyncio.to_thread(self.convert, amount, src, dst, on)
