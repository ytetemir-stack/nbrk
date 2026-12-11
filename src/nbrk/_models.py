"""Data models."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


class NBRKError(Exception):
    """Raised when the National Bank feed cannot be fetched or parsed."""


@dataclass(frozen=True, slots=True)
class Rate:
    """Official rate of one currency against the tenge (KZT)."""

    code: str
    """ISO 4217 code, e.g. ``"USD"``."""
    name: str
    """Currency name as published by the National Bank (in Russian)."""
    value: Decimal
    """Tenge for ``quant`` units of the currency."""
    quant: int
    """Number of currency units the value refers to (e.g. 10 for JPY)."""
    change: Decimal
    """Change of ``value`` since the previous rate."""

    @property
    def per_unit(self) -> Decimal:
        """Tenge for one unit of the currency."""
        return self.value / self.quant

    def __str__(self) -> str:
        sign = "+" if self.change > 0 else ""
        return f"{self.quant} {self.code} = {self.value} KZT ({sign}{self.change})"


@dataclass(frozen=True, slots=True)
class Rates:
    """All official rates set for one date."""

    date: date
    rates: dict[str, Rate]

    def __getitem__(self, code: str) -> Rate:
        try:
            return self.rates[code.upper()]
        except KeyError:
            raise KeyError(f"No rate for {code!r} on {self.date:%d.%m.%Y}") from None

    def __contains__(self, code: object) -> bool:
        return isinstance(code, str) and code.upper() in self.rates

    def __iter__(self):
        return iter(self.rates.values())

    def __len__(self) -> int:
        return len(self.rates)

    def per_unit(self, code: str) -> Decimal:
        """Tenge for one unit of ``code``; ``KZT`` gives 1."""
        if code.upper() == "KZT":
            return Decimal(1)
        return self[code].per_unit

    def convert(self, amount: Decimal | int | float | str, src: str, dst: str = "KZT") -> Decimal:
        """Convert ``amount`` from ``src`` to ``dst`` through the tenge.

        Either side may be ``"KZT"``. Floats are converted via ``str`` to avoid
        binary rounding artefacts. The result is not rounded.
        """
        if isinstance(amount, float):
            amount = str(amount)
        return Decimal(amount) * self.per_unit(src) / self.per_unit(dst)
