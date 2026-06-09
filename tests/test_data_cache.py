import pandas as pd

from ai_portfolio_lab.data.cache import (
    build_cache_key,
    cache_exists,
    get_cache_dir,
    load_price_frame,
    save_price_frame,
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


def test_get_cache_dir_returns_kind_specific_directory(tmp_path) -> None:
    assert get_cache_dir("raw", tmp_path) == tmp_path / "raw"
    assert get_cache_dir("processed", tmp_path) == tmp_path / "processed"


def test_build_cache_key_returns_csv_filename() -> None:
    key = build_cache_key(("SPY", "BTC-USD"), "2024-01-01", "2024-02-01")

    assert key.endswith(".csv")
    assert "SPY_BTC-USD" in key
