# Changelog

## 0.1.0 (2026-12-11)

First release.

- Official KZT rates for any date from the National Bank of Kazakhstan feed
- Falls back to the closest earlier date on weekends and holidays
- Conversion between any two currencies through the tenge, in `Decimal`
- Sync and async API, in-memory cache, no dependencies
- `nbrk` command-line tool
