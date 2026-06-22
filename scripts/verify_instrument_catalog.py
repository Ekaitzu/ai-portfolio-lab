"""Verify the AI Portfolio Lab instrument catalog.

Offline validation is the default and is safe for automated checks. Optional online
provider checks require ``--online`` and never mutate catalog data.
"""

from __future__ import annotations

import argparse
from datetime import date, timedelta

import pandas as pd

from ai_portfolio_lab.data.loaders import download_price_history
from ai_portfolio_lab.domain.catalog import (
    HISTORICAL_SERIES,
    get_preferred_listing,
)
from ai_portfolio_lab.domain.catalog_validation import validate_catalog


def main() -> int:
    """Run catalog validation and print a readable report."""
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--online",
        action="store_true",
        help="Optionally verify provider symbols over a short recent range.",
    )
    args = parser.parse_args()

    result = validate_catalog()
    print("Instrument catalog offline validation")
    print(f"Errors: {len(result.errors)}")
    print(f"Warnings: {len(result.warnings)}")
    for error in result.errors:
        print(f"ERROR: {error}")
    for warning in result.warnings:
        print(f"WARNING: {warning}")

    online_failures = 0
    if args.online:
        online_failures = _run_online_checks()

    return 0 if result.ok and online_failures == 0 else 1


def _run_online_checks() -> int:
    end = date.today()
    start = end - timedelta(days=45)
    failures = 0
    print("Online provider-symbol check")
    for series in HISTORICAL_SERIES:
        if not series.available_for_simulation or series.provider_symbol is None:
            continue
        listing = get_preferred_listing(series.instrument_id)
        currency = None if listing is None else listing.trading_currency
        listing_id = None if listing is None else listing.id
        prefix = (
            f"{series.instrument_id} | provider={series.data_provider} | "
            f"listing={listing_id} | symbol={series.provider_symbol} | "
            f"currency={currency} | series_type={series.series_type}"
        )
        try:
            prices = download_price_history(
                [series.provider_symbol], start=start, end=end
            )
        except Exception as exc:  # pragma: no cover - explicit manual workflow
            failures += 1
            print(f"PROVIDER_FAILURE | {prefix} | reason={exc}")
            continue
        if prices.empty or series.provider_symbol not in prices.columns:
            failures += 1
            print(f"INVALID_SYMBOL | {prefix} | reason=no usable price column")
        else:
            observed = prices[series.provider_symbol].dropna()
            if observed.empty:
                failures += 1
                print(f"INVALID_SYMBOL | {prefix} | reason=no finite observations")
                continue
            earliest = pd.Timestamp(observed.index[0]).strftime("%Y-%m-%d")
            latest = pd.Timestamp(observed.index[-1]).strftime("%Y-%m-%d")
            print(
                "OK | "
                f"{prefix} | earliest={earliest} | latest={latest} | "
                f"observations={len(observed)}"
            )
    return failures


if __name__ == "__main__":
    raise SystemExit(main())
