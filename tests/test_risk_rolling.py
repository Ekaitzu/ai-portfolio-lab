import numpy as np
import pandas as pd
import pytest

from ai_portfolio_lab.risk.rolling import (
    calculate_asset_returns,
    calculate_rolling_correlation,
    calculate_rolling_volatility,
)


def test_calculate_rolling_volatility_uses_sample_std_and_annualization() -> None:
    returns = pd.Series(
        [0.01, 0.03, -0.01],
        index=pd.date_range("2024-01-01", periods=3, freq="D", name="date"),
    )

    volatility = calculate_rolling_volatility(
        returns,
        window=2,
        annualization_periods=4,
    )

    expected_second = pd.Series([0.01, 0.03]).std(ddof=1) * np.sqrt(4)
    assert pd.isna(volatility.iloc[0])
    assert volatility.iloc[1] == pytest.approx(expected_second)


def test_calculate_rolling_correlation_aligns_by_date() -> None:
    portfolio_returns = pd.Series(
        [0.01, 0.02, 0.03],
        index=pd.DatetimeIndex(["2024-01-01", "2024-01-02", "2024-01-03"]),
    )
    benchmark_returns = pd.Series(
        [0.04, 0.06, 0.08],
        index=pd.DatetimeIndex(["2024-01-02", "2024-01-03", "2024-01-04"]),
    )

    correlation = calculate_rolling_correlation(
        portfolio_returns,
        benchmark_returns,
        window=2,
    )

    assert correlation.index.tolist() == [
        pd.Timestamp("2024-01-02"),
        pd.Timestamp("2024-01-03"),
    ]
    assert pd.isna(correlation.iloc[0])
    assert correlation.iloc[1] == pytest.approx(1.0)


def test_calculate_asset_returns_from_cleaned_prices() -> None:
    prices = pd.DataFrame(
        {
            "SPY": [100.0, 110.0, 121.0],
            "QQQ": [200.0, 180.0, 198.0],
        },
        index=pd.date_range("2024-01-01", periods=3, freq="D", name="date"),
    )

    returns = calculate_asset_returns(prices)

    expected = pd.DataFrame(
        {
            "SPY": [0.10, 0.10],
            "QQQ": [-0.10, 0.10],
        },
        index=pd.date_range("2024-01-02", periods=2, freq="D", name="date"),
    )
    pd.testing.assert_frame_equal(
        returns,
        expected,
        check_exact=False,
        check_freq=False,
    )
