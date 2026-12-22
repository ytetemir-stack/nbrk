# nbrk 🇰🇿

[![PyPI](https://img.shields.io/pypi/v/nbrk?cacheSeconds=3600)](https://pypi.org/project/nbrk/)
[![Python](https://img.shields.io/pypi/pyversions/nbrk?cacheSeconds=3600)](https://pypi.org/project/nbrk/)
[![CI](https://github.com/ytetemir-stack/nbrk/actions/workflows/ci.yml/badge.svg)](https://github.com/ytetemir-stack/nbrk/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Official exchange rates of the **National Bank of Kazakhstan** (Национальный Банк РК) for Python.

- 📅 Rates for **any date**, with automatic fallback to the last working day on weekends and holidays
- 💱 **Conversion** between any two currencies through the tenge
- 🎯 Exact **`Decimal`** arithmetic, so no float rounding errors in money
- ⚡ **Sync and async** API, in-memory cache
- 📦 **Zero dependencies**, typed (`py.typed`), Python 3.10+
- 🖥 **`nbrk`** command-line tool

Data comes from the bank's public feed `nationalbank.kz/rss/get_rates.cfm`.

## Demo

[![nbrk in a terminal: today's rates, any date, conversion, Python API](https://raw.githubusercontent.com/ytetemir-stack/nbrk/main/docs/media/nbrk-demo.gif)](https://github.com/ytetemir-stack/nbrk/blob/main/docs/media/nbrk-demo.mp4)

<sub>Real output of `nbrk` against the live National Bank feed, recorded on 23.12.2026. [MP4 version](https://github.com/ytetemir-stack/nbrk/blob/main/docs/media/nbrk-demo.mp4). Stills: [rates](https://raw.githubusercontent.com/ytetemir-stack/nbrk/main/docs/media/screen-0.jpg), [any date](https://raw.githubusercontent.com/ytetemir-stack/nbrk/main/docs/media/screen-1.jpg), [convert](https://raw.githubusercontent.com/ytetemir-stack/nbrk/main/docs/media/screen-2.jpg), [Python](https://raw.githubusercontent.com/ytetemir-stack/nbrk/main/docs/media/screen-3.jpg).</sub>

## Install

```bash
pip install nbrk
```

## Usage

```python
import nbrk

usd = nbrk.rate("USD")              # latest official rate
print(usd.value, usd.change)        # Decimal tenge for 1 USD, change since the previous rate

nbrk.rate("EUR", "2026-12-01")      # on a specific date (YYYY-MM-DD, DD.MM.YYYY or date)

nbrk.convert(100, "USD")            # 100 USD → KZT
nbrk.convert(50_000, "KZT", "EUR")  # KZT → EUR
nbrk.convert(250, "CNY", "RUB")     # cross rate through the tenge

r = nbrk.latest()                   # all currencies for one date
print(r.date, len(r))
for x in r:
    print(x.code, x.name, x.per_unit)
```

Some currencies are quoted per 10 or 100 units (for example JPY). `value` is tenge for `quant` units, and `per_unit` is tenge for one unit. `convert` handles this for you.

### Async

Every function has an `a`-prefixed twin, handy in Telegram bots and web apps:

```python
rate = await nbrk.arate("USD")
kzt = await nbrk.aconvert(100, "USD")
```

### Client options

```python
client = nbrk.Client(timeout=10)
client.latest("2026-12-12", max_days_back=10)
```

`nbrk.rates(day)` returns the rates set for exactly that day, which is empty on weekends. `nbrk.latest(day)` goes back to the closest day that has them. If the bank is unreachable, `nbrk.NBRKError` is raised.

## Command line

```console
$ nbrk -d 2026-12-10 AUD AZN
National Bank of Kazakhstan, 10.12.2026
     1 AUD =     309.11 KZT  ▲ 4.44
     1 AZN =     276.98 KZT  ▲ 3.77

$ nbrk convert 100 USD          # to tenge
$ nbrk convert 1000 KZT EUR
$ nbrk --all                    # every currency
```

## Development

```bash
pip install -e . pytest ruff
pytest
ruff check . && ruff format --check .
```

Tests run offline against a saved copy of the feed. Releases are published to PyPI from GitHub Actions when a GitHub release is created.

## License

MIT. Not affiliated with the National Bank of Kazakhstan.
