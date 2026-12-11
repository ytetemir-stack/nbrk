"""Command line: ``nbrk``, ``nbrk USD EUR``, ``nbrk -d 2026-12-01``, ``nbrk convert 100 USD``."""

from __future__ import annotations

import argparse
import sys
from decimal import Decimal, InvalidOperation

from . import Client, NBRKError, __version__

DEFAULT_CODES = ["USD", "EUR", "RUB", "CNY", "GBP", "JPY"]


def _fmt(x: Decimal, places: int = 2) -> str:
    return f"{x:,.{places}f}".replace(",", " ")


def main(argv: list[str] | None = None, client: Client | None = None) -> int:
    p = argparse.ArgumentParser(prog="nbrk", description="Official KZT rates from the National Bank of Kazakhstan")
    p.add_argument("-V", "--version", action="version", version=f"nbrk {__version__}")
    p.add_argument("-d", "--date", help="date as YYYY-MM-DD or DD.MM.YYYY (default: today)")
    p.add_argument("-a", "--all", action="store_true", help="show every currency")
    p.add_argument("args", nargs="*", help="currency codes, or: convert AMOUNT FROM [TO]")
    ns = p.parse_args(argv)
    client = client or Client()

    try:
        r = client.latest(ns.date)
        if ns.args[:1] == ["convert"]:
            if len(ns.args) not in (3, 4):
                p.error("usage: nbrk convert AMOUNT FROM [TO]")
            try:
                amount = Decimal(ns.args[1].replace(",", "."))
            except InvalidOperation:
                p.error(f"bad amount: {ns.args[1]}")
            src, dst = ns.args[2].upper(), (ns.args[3] if len(ns.args) == 4 else "KZT").upper()
            result = r.convert(amount, src, dst)
            print(f"{_fmt(amount)} {src} = {_fmt(result)} {dst}  (rate of {r.date:%d.%m.%Y})")
            return 0

        codes = [c.upper() for c in ns.args] or ([x.code for x in r] if ns.all else DEFAULT_CODES)
        print(f"National Bank of Kazakhstan, {r.date:%d.%m.%Y}")
        for code in codes:
            if code not in r:
                print(f"  {code}: no rate", file=sys.stderr)
                continue
            x = r[code]
            arrow = "▲" if x.change > 0 else "▼" if x.change < 0 else " "
            print(f"  {x.quant:>4} {code} = {_fmt(x.value):>10} KZT  {arrow} {_fmt(abs(x.change))}")
        return 0
    except (NBRKError, KeyError, ValueError) as e:
        print(f"nbrk: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
