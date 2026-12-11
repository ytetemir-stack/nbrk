"""Parsing of the National Bank RSS feed."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from ._models import NBRKError, Rate, Rates


def _dec(text: str | None, default: str = "0") -> Decimal:
    t = (text or "").strip().replace(",", ".").replace(" ", "") or default
    return Decimal(t)


def parse_rates(xml_text: str | bytes, on: date) -> Rates:
    """Parse the ``get_rates.cfm`` feed into :class:`Rates`.

    ``on`` is the requested date; it is used when the feed has no ``<date>``.
    An empty ``Rates`` means the bank has not set rates for that date yet.
    """
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as e:
        raise NBRKError(f"Bad XML from the National Bank: {e}") from e

    feed_date = on
    raw_date = (root.findtext("date") or "").strip()
    if raw_date:
        try:
            feed_date = datetime.strptime(raw_date, "%d.%m.%Y").date()
        except ValueError:
            pass

    rates: dict[str, Rate] = {}
    for item in root.iter("item"):
        code = (item.findtext("title") or "").strip().upper()
        if not code:
            continue
        try:
            value = _dec(item.findtext("description"), "")
            quant = int(_dec(item.findtext("quant"), "1")) or 1
            change = _dec(item.findtext("change"))
        except (InvalidOperation, ValueError):
            continue
        name = (item.findtext("fullname") or code).strip().capitalize()
        rates[code] = Rate(code=code, name=name, value=value, quant=quant, change=change)
    return Rates(date=feed_date, rates=rates)
