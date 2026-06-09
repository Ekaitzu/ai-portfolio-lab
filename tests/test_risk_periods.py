import pandas as pd
import pytest

from ai_portfolio_lab.risk.periods import (
    calculate_annual_returns,
    calculate_monthly_returns,
    get_worst_months,
    get_worst_years,
)


def test_calculate_monthly_returns_compounds_daily_returns() -> None:
    returns = pd.Series(
        [0.10, 0.05, -0.02, 0.03],
        index=pd.DatetimeIndex(
            ["2024-01-30", "2024-01-31", "2024-02-01", "2024-02-02"],
            name="date",
        ),
    )

    monthly = calculate_monthly_returns(returns)

    expected = pd.Series(
        [(1.10 * 1.05) - 1.0, (0.98 * 1.03) - 1.0],
        index=pd.DatetimeIndex(["2024-01-31", "2024-02-29"], name="date"),
        name="monthly_return",
    )
    pd.testing.assert_series_equal(monthly, expected, check_freq=False)


def test_calculate_annual_returns_compounds_daily_returns() -> None:
    returns = pd.Series(
        [0.10, 0.05, -0.02],
        index=pd.DatetimeIndex(
            ["2023-12-29", "2024-01-02", "2024-01-03"],
            name="date",
        ),
    )

    annual = calculate_annual_returns(returns)

    expected = pd.Series(
        {2023: 0.10, 2024: (1.05 * 0.98) - 1.0},
        name="annual_return",
    )
    expected.index.name = "year"
    pd.testing.assert_series_equal(annual, expected, check_index_type=False)


def test_worst_months_sort_lowest_returns_first() -> None:
    returns = pd.Series(
        [0.10, -0.20, -0.05],
        index=pd.DatetimeIndex(
            ["2024-01-31", "2024-02-29", "2024-03-31"],
            name="date",
        ),
    )

    worst = get_worst_months(returns, n=2)

    assert worst["period"].tolist() == ["2024-02", "2024-03"]
    assert worst["return"].tolist() == pytest.approx([-0.20, -0.05])


def test_worst_years_sort_lowest_returns_first() -> None:
    returns = pd.Series(
        [-0.10, 0.20, -0.05],
        index=pd.DatetimeIndex(
            ["2022-12-31", "2023-12-31", "2024-12-31"],
            name="date",
        ),
    )

    worst = get_worst_years(returns, n=2)

    assert worst["period"].tolist() == ["2022", "2024"]
    assert worst["return"].tolist() == pytest.approx([-0.10, -0.05])
