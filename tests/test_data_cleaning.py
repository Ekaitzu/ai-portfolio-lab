import numpy as np
import pandas as pd
import pytest

from ai_portfolio_lab.data.cleaning import (
    DataValidationError,
    align_price_frame,
    clean_price_frame,
    validate_price_frame,
)


def test_validate_price_frame_rejects_duplicate_dates() -> None:
    prices = pd.DataFrame(
        {"SPY": [100.0, 101.0]},
        index=pd.DatetimeIndex(["2024-01-02", "2024-01-02"], name="date"),
    )

    with pytest.raises(DataValidationError, match="duplicate dates"):
        validate_price_frame(prices)


def test_validate_price_frame_rejects_unsorted_dates() -> None:
    prices = pd.DataFrame(
        {"SPY": [101.0, 100.0]},
        index=pd.DatetimeIndex(["2024-01-02", "2024-01-01"], name="date"),
    )

    with pytest.raises(DataValidationError, match="sorted ascending"):
        validate_price_frame(prices)


def test_validate_price_frame_rejects_non_positive_prices() -> None:
    prices = pd.DataFrame(
        {"SPY": [100.0, 0.0]},
        index=pd.DatetimeIndex(["2024-01-01", "2024-01-02"], name="date"),
    )

    with pytest.raises(DataValidationError, match="non-positive"):
        validate_price_frame(prices)


def test_clean_price_frame_normalizes_timezone_and_values() -> None:
    prices = pd.DataFrame(
        {"SPY": ["100.0", "101.0"]},
        index=pd.DatetimeIndex(
            ["2024-01-01 00:00:00+00:00", "2024-01-02 00:00:00+00:00"]
        ),
    )

    cleaned = clean_price_frame(prices)

    assert cleaned.index.name == "date"
    assert cleaned.index.tz is None
    assert cleaned["SPY"].dtype == "float64"


def test_align_price_frame_forward_fills_missing_dates() -> None:
    prices = pd.DataFrame(
        {
            "SPY": [np.nan, 100.0, 101.0, np.nan],
            "BTC-USD": [30000.0, 30100.0, 30200.0, 30300.0],
        },
        index=pd.DatetimeIndex(
            ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04"],
            name="date",
        ),
    )

    aligned = align_price_frame(prices)

    expected_index = pd.DatetimeIndex(
        ["2024-01-02", "2024-01-03", "2024-01-04"],
        name="date",
    )
    pd.testing.assert_index_equal(aligned.index, expected_index)
    assert aligned.loc["2024-01-04", "SPY"] == 101.0
    assert aligned.loc["2024-01-04", "BTC-USD"] == 30300.0


def test_align_price_frame_drops_leading_missing_rows() -> None:
    prices = pd.DataFrame(
        {
            "SPY": [np.nan, np.nan, 100.0],
            "BTC-USD": [30000.0, 30100.0, 30200.0],
        },
        index=pd.DatetimeIndex(
            ["2024-01-01", "2024-01-02", "2024-01-03"],
            name="date",
        ),
    )

    aligned = align_price_frame(prices)

    assert list(aligned.index) == [pd.Timestamp("2024-01-03")]
