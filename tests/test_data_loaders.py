import sys
from types import SimpleNamespace

import pandas as pd
import pytest

from ai_portfolio_lab.data import load_price_history
from ai_portfolio_lab.data.cleaning import DataValidationError
from ai_portfolio_lab.data.loaders import DEFAULT_ASSETS, download_price_history


def test_load_price_history_is_exported_from_data_package() -> None:
    assert callable(load_price_history)


def test_default_assets_include_initial_examples() -> None:
    assert DEFAULT_ASSETS == (
        "SPY",
        "QQQ",
        "GLD",
        "TLT",
        "SHY",
        "BTC-USD",
        "ETH-USD",
    )


def test_download_price_history_uses_adjusted_close_for_single_symbol(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    dates = pd.DatetimeIndex(["2024-01-01", "2024-01-02"], name="date")
    captured_download_kwargs: dict[str, object] = {}

    def download(**kwargs: object) -> pd.DataFrame:
        captured_download_kwargs.update(kwargs)
        return pd.DataFrame(
            {"Close": [90.0, 91.0], "Adj Close": [100.0, 101.0]},
            index=dates,
        )

    monkeypatch.setitem(
        sys.modules,
        "yfinance",
        SimpleNamespace(download=download),
    )

    prices = download_price_history("SPY", "2024-01-01", "2024-01-03")

    expected = pd.DataFrame({"SPY": [100.0, 101.0]}, index=dates)
    pd.testing.assert_frame_equal(prices, expected)
    assert captured_download_kwargs["auto_adjust"] is False
    assert captured_download_kwargs["group_by"] == "column"


def test_download_price_history_uses_adjusted_close_for_multi_symbol(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    dates = pd.DatetimeIndex(["2024-01-01", "2024-01-02"], name="date")
    columns = pd.MultiIndex.from_tuples(
        [
            ("Close", "SPY"),
            ("Close", "QQQ"),
            ("Adj Close", "SPY"),
            ("Adj Close", "QQQ"),
        ]
    )

    def download(**_kwargs: object) -> pd.DataFrame:
        return pd.DataFrame(
            [
                [90.0, 190.0, 100.0, 200.0],
                [91.0, 191.0, 101.0, 202.0],
            ],
            index=dates,
            columns=columns,
        )

    monkeypatch.setitem(
        sys.modules,
        "yfinance",
        SimpleNamespace(download=download),
    )

    prices = download_price_history(("SPY", "QQQ"), "2024-01-01", "2024-01-03")

    expected = pd.DataFrame(
        {"SPY": [100.0, 101.0], "QQQ": [200.0, 202.0]},
        index=dates,
    )
    pd.testing.assert_frame_equal(prices, expected)


def test_download_price_history_rejects_raw_close_without_adjusted_close(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    dates = pd.DatetimeIndex(["2024-01-01", "2024-01-02"], name="date")

    def download(**_kwargs: object) -> pd.DataFrame:
        return pd.DataFrame({"Close": [100.0, 101.0]}, index=dates)

    monkeypatch.setitem(
        sys.modules,
        "yfinance",
        SimpleNamespace(download=download),
    )

    with pytest.raises(DataValidationError, match="required adjusted price field"):
        download_price_history("SPY", "2024-01-01", "2024-01-03")


def test_download_price_history_rejects_missing_price_columns(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    dates = pd.DatetimeIndex(["2024-01-01", "2024-01-02"], name="date")

    def download(**_kwargs: object) -> pd.DataFrame:
        return pd.DataFrame({"Open": [100.0, 101.0]}, index=dates)

    monkeypatch.setitem(
        sys.modules,
        "yfinance",
        SimpleNamespace(download=download),
    )

    with pytest.raises(DataValidationError, match="required adjusted price field"):
        download_price_history("SPY", "2024-01-01", "2024-01-03")
