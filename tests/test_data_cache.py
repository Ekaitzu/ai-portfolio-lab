import pandas as pd
import pytest

from ai_portfolio_lab.data.cache import (
    CACHE_DIR_ENV_VAR,
    CACHE_FORMAT_VERSION,
    CacheMetadata,
    CacheSeriesMetadata,
    build_cache_key,
    cache_exists,
    get_cache_dir,
    get_cache_metadata_path,
    load_cache_metadata,
    load_price_frame,
    resolve_cache_root,
    save_price_frame,
    save_price_frame_with_metadata,
)


def test_cache_save_load_round_trip_preserves_price_frame(tmp_path) -> None:
    prices = pd.DataFrame(
        {
            "SPY": [100.0, 101.5],
            "QQQ": [200.0, 203.0],
        },
        index=pd.DatetimeIndex(["2024-01-01", "2024-01-02"], name="date"),
    )
    path = tmp_path / "prices.csv"

    save_price_frame(prices, path)
    loaded = load_price_frame(path)

    assert cache_exists(path)
    pd.testing.assert_frame_equal(loaded, prices)


def test_cache_save_with_metadata_round_trip_preserves_sidecar(tmp_path) -> None:
    prices = pd.DataFrame(
        {"SPY": [100.0, 101.5]},
        index=pd.DatetimeIndex(["2024-01-01", "2024-01-02"], name="date"),
    )
    path = tmp_path / "prices.csv"
    metadata = CacheMetadata(
        format_version=CACHE_FORMAT_VERSION,
        provider="yfinance",
        interval="1d",
        requested_symbols=["SPY"],
        requested_start_date="2024-01-01",
        requested_end_date="2024-01-02",
        actual_start_date="2024-01-01",
        actual_end_date="2024-01-02",
        retrieved_at="2024-01-02T12:00:00Z",
        price_series_semantics="adjusted_close_real_market_observations",
        price_policy_version="1.0",
        price_field="Adj Close",
        adjustment_basis="provider_adjusted_close",
        distributions_adjusted=True,
        splits_adjusted=True,
        series_kind="provider_adjusted_market_price",
        validation_policy="real_market_data_v1",
        alignment_policy=None,
        series=[
            CacheSeriesMetadata(
                requested_symbol="SPY",
                provider_symbol="SPY",
                instrument_id="legacy.us_sp500.spy",
                listing_id="listing.legacy.spy.nyse",
                provider="yfinance",
                currency="USD",
                series_type="exact_market_price",
                actual_start_date="2024-01-01",
                actual_end_date="2024-01-02",
                observation_count=2,
            )
        ],
    )

    save_price_frame_with_metadata(prices, path, metadata)

    assert cache_exists(path)
    assert get_cache_metadata_path(path).is_file()
    pd.testing.assert_frame_equal(load_price_frame(path), prices)
    assert load_cache_metadata(path) == metadata


def test_get_cache_dir_returns_kind_specific_directory(tmp_path) -> None:
    assert get_cache_dir("raw", tmp_path) == tmp_path / "raw"
    assert get_cache_dir("processed", tmp_path) == tmp_path / "processed"


def test_build_cache_key_returns_csv_filename() -> None:
    key = build_cache_key(("SPY", "BTC-USD"), "2024-01-01", "2024-02-01")

    assert key.endswith(".csv")
    assert "yfinance_BTC-USD_SPY" in key


def test_build_cache_key_is_symbol_order_independent() -> None:
    left = build_cache_key(("SPY", "QQQ"), "2024-01-01", "2024-02-01")
    right = build_cache_key(("QQQ", "SPY"), "2024-01-01", "2024-02-01")

    assert left == right


def test_build_cache_key_includes_price_policy() -> None:
    adjusted = build_cache_key(
        ("SPY",),
        "2024-01-01",
        "2024-02-01",
        price_policy_version="1.0",
        price_field="Adj Close",
        adjustment_basis="provider_adjusted_close",
    )
    raw = build_cache_key(
        ("SPY",),
        "2024-01-01",
        "2024-02-01",
        price_policy_version="0.9",
        price_field="Close",
        adjustment_basis="raw_market_close",
    )

    assert adjusted != raw


def test_resolve_cache_root_uses_environment_variable(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(CACHE_DIR_ENV_VAR, str(tmp_path))

    assert resolve_cache_root() == tmp_path
