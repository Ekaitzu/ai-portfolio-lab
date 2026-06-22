"""Verify the AI Portfolio Lab instrument catalog.

Offline validation is the default and is safe for automated checks. Optional online
provider checks require ``--online`` and never mutate catalog data.
"""

# ruff: noqa: E402, I001

from __future__ import annotations

import argparse
import os
import sys
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ai_portfolio_lab.data.loaders import download_price_history
from ai_portfolio_lab.domain.catalog import (
    HISTORICAL_SERIES,
    get_preferred_listing,
)
from ai_portfolio_lab.domain.catalog_validation import validate_catalog
from backend.api.schemas.backtest import BacktestRequest
from backend.api.services import load_price_data_for_request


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
    with TemporaryDirectory() as cache_dir:
        original_cache_dir = os.environ.get("AI_PORTFOLIO_LAB_CACHE_DIR")
        os.environ["AI_PORTFOLIO_LAB_CACHE_DIR"] = cache_dir
        try:
            for series in HISTORICAL_SERIES:
                if (
                    not series.available_for_simulation
                    or series.provider_symbol is None
                ):
                    continue
                listing = get_preferred_listing(series.instrument_id)
                currency = None if listing is None else listing.trading_currency
                listing_id = None if listing is None else listing.id
                prefix = (
                    f"{series.instrument_id} | provider={series.data_provider} | "
                    f"listing={listing_id} | symbol={series.provider_symbol} | "
                    f"currency={currency} | series_type={series.series_type}"
                )
                failures += _verify_provider_symbol(
                    prefix,
                    series.provider_symbol,
                    start,
                    end,
                )
                failures += _verify_service_retrieval(prefix, series.instrument_id)
        finally:
            if original_cache_dir is None:
                os.environ.pop("AI_PORTFOLIO_LAB_CACHE_DIR", None)
            else:
                os.environ["AI_PORTFOLIO_LAB_CACHE_DIR"] = original_cache_dir
    return failures


def _verify_provider_symbol(
    prefix: str,
    provider_symbol: str,
    start: date,
    end: date,
) -> int:
    try:
        prices = download_price_history([provider_symbol], start=start, end=end)
    except Exception as exc:  # pragma: no cover - explicit manual workflow
        print(f"PROVIDER_FAILURE | {prefix} | reason={exc}")
        return 1
    if prices.empty or provider_symbol not in prices.columns:
        print(f"INVALID_SYMBOL | {prefix} | reason=no usable price column")
        return 1
    observed = prices[provider_symbol].dropna()
    if observed.empty:
        print(f"INVALID_SYMBOL | {prefix} | reason=no finite observations")
        return 1
    earliest = pd.Timestamp(observed.index[0]).strftime("%Y-%m-%d")
    latest = pd.Timestamp(observed.index[-1]).strftime("%Y-%m-%d")
    print(
        "OK | "
        f"{prefix} | earliest={earliest} | latest={latest} | "
        f"observations={len(observed)}"
    )
    return 0


def _verify_service_retrieval(prefix: str, instrument_id: str) -> int:
    request = BacktestRequest(
        instrument_ids=[instrument_id],
        start_date=date(2024, 1, 6),
        end_date=date(2024, 2, 4),
        weights={instrument_id: 1.0},
        initial_capital=10_000,
        data_mode="auto",
    )
    try:
        first = load_price_data_for_request(request)
        second = load_price_data_for_request(request)
    except Exception as exc:  # pragma: no cover - explicit manual workflow
        print(f"SERVICE_FAILURE | {prefix} | reason={exc}")
        return 1
    if first.data_source.actual_source != "live":
        print(f"SERVICE_FAILURE | {prefix} | reason=first request did not fetch live")
        return 1
    if second.data_source.actual_source != "cache":
        print(f"SERVICE_FAILURE | {prefix} | reason=second request did not use cache")
        return 1
    print(
        "SERVICE_OK | "
        f"{prefix} | requested=2024-01-06..2024-02-04 | "
        f"effective={first.data_source.effective_start_date}.."
        f"{first.data_source.effective_end_date} | cache_reuse=yes"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
