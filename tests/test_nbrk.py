import asyncio
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from nbrk import Client, NBRKError, parse_rates
from nbrk.__main__ import main

FEED = (Path(__file__).parent / "feed.xml").read_bytes()
EMPTY = b"<rates><date></date></rates>"
DAY = date(2026, 12, 10)


class FakeFetch:
    """Serves the sample feed for DAY and an empty feed for any other date."""

    def __init__(self):
        self.urls: list[str] = []

    def __call__(self, url: str, timeout: float) -> bytes:
        self.urls.append(url)
        return FEED if url.endswith("10.12.2026") else EMPTY


@pytest.fixture
def fetch():
    return FakeFetch()


@pytest.fixture
def client(fetch):
    return Client(fetch=fetch)


def test_parse():
    r = parse_rates(FEED, DAY)
    assert r.date == DAY
    assert set(r.rates) == {"USD", "EUR", "JPY"}  # broken XXX row is skipped
    usd = r["usd"]
    assert usd.value == Decimal("500.00")
    assert usd.change == Decimal("1.50")
    assert usd.name == "Доллар сша"
    assert r["JPY"].quant == 10
    assert r["JPY"].per_unit == Decimal("3.34")
    assert "eur" in r and "GBP" not in r
    assert len(r) == 3


def test_parse_bad_xml():
    with pytest.raises(NBRKError):
        parse_rates(b"<html>oops", DAY)


def test_unknown_code():
    with pytest.raises(KeyError, match="GBP"):
        parse_rates(FEED, DAY)["GBP"]


def test_convert():
    r = parse_rates(FEED, DAY)
    assert r.convert(100, "USD", "KZT") == Decimal("50000")
    assert r.convert("50000", "KZT", "USD") == Decimal("100")
    assert r.convert(110, "USD", "EUR") == Decimal("100")
    assert r.convert(0.1, "USD") == Decimal("50.0")  # float goes through str, no binary noise
    assert r.convert(1000, "JPY") == Decimal("3340")


def test_latest_falls_back_to_previous_day(client, fetch):
    r = client.latest("2026-12-12")  # Saturday → empty, Friday → empty, Thursday → rates
    assert r.date == DAY
    assert [u[-10:] for u in fetch.urls] == ["12.12.2026", "11.12.2026", "10.12.2026"]


def test_latest_gives_up(client):
    with pytest.raises(NBRKError, match="No rates"):
        client.latest(date(2026, 12, 1), max_days_back=3)


def test_cache(client, fetch):
    client.rates(DAY)
    client.rates("10.12.2026")
    assert len(fetch.urls) == 1
    client.rates(date(2026, 12, 11))
    client.rates(date(2026, 12, 11))
    assert len(fetch.urls) == 3  # empty results are not cached


def test_bad_date(client):
    with pytest.raises(ValueError):
        client.rates("yesterday")


def test_async(client):
    async def go():
        return await client.aconvert(2, "USD", on=DAY), (await client.arate("EUR", DAY)).value

    assert asyncio.run(go()) == (Decimal("1000.00"), Decimal("550.00"))


def test_cli_table(client, capsys):
    assert main(["-d", "2026-12-10", "usd", "jpy"], client=client) == 0
    out = capsys.readouterr().out
    assert "10.12.2026" in out
    assert "1 USD =     500.00 KZT  ▲ 1.50" in out
    assert "10 JPY =      33.40 KZT" in out


def test_cli_convert(client, capsys):
    assert main(["-d", "10.12.2026", "convert", "1000", "usd", "eur"], client=client) == 0
    assert "1 000.00 USD = 909.09 EUR" in capsys.readouterr().out


def test_cli_error(client, capsys):
    assert main(["-d", "2026-12-01"], client=client) == 1
    assert "nbrk:" in capsys.readouterr().err
