import numpy as np
import pandas as pd
import pytest

from ai_portfolio_lab.backtesting.metrics import calculate_portfolio_metrics


def test_cagr_known_example() -> None:
    returns = pd.Series(
        [0.0, 0.21],
        index=pd.DatetimeIndex(["2024-01-01", "2025-01-01"], name="date"),
    )

    metrics = calculate_portfolio_metrics(returns)

    expected = 1.21 ** (1 / (366 / 365.25)) - 1
    assert metrics.cagr == pytest.approx(expected)


def test_max_drawdown_known_example() -> None:
    returns = pd.Series(
        [0.0, 0.10, -0.20, 0.05],
        index=pd.date_range("2024-01-01", periods=4, freq="D", name="date"),
    )

    metrics = calculate_portfolio_metrics(returns)

    assert metrics.max_drawdown == pytest.approx(-0.20)


def test_max_drawdown_uses_initial_baseline_for_first_loss() -> None:
    returns = pd.Series(
        [-0.10, 0.05],
        index=pd.date_range("2024-01-01", periods=2, freq="D", name="date"),
    )

    metrics = calculate_portfolio_metrics(returns)

    assert metrics.max_drawdown == pytest.approx(-0.10)


def test_annualized_volatility_known_example() -> None:
    returns = pd.Series(
        [0.01, 0.03, -0.02],
        index=pd.date_range("2024-01-01", periods=3, freq="D", name="date"),
    )

    metrics = calculate_portfolio_metrics(returns, annualization_periods=4)

    assert metrics.annualized_volatility == pytest.approx(
        returns.std(ddof=1) * np.sqrt(4)
    )


def test_sharpe_and_sortino_handle_zero_volatility() -> None:
    returns = pd.Series(
        [0.0, 0.0, 0.0],
        index=pd.date_range("2024-01-01", periods=3, freq="D", name="date"),
    )

    metrics = calculate_portfolio_metrics(returns)

    assert metrics.sharpe_ratio == 0.0
    assert metrics.sortino_ratio == 0.0


def test_calmar_ratio_known_example() -> None:
    returns = pd.Series(
        [0.0, 0.20, -0.10],
        index=pd.DatetimeIndex(["2024-01-01", "2025-01-01", "2026-01-01"]),
    )

    metrics = calculate_portfolio_metrics(returns)

    assert metrics.calmar_ratio == pytest.approx(
        metrics.cagr / abs(metrics.max_drawdown)
    )


def test_annual_returns_compound_by_calendar_year() -> None:
    returns = pd.Series(
        [0.10, 0.05, -0.02],
        index=pd.DatetimeIndex(["2023-12-29", "2024-01-02", "2024-01-03"]),
    )

    metrics = calculate_portfolio_metrics(returns)

    expected = pd.Series(
        {2023: 0.10, 2024: (1.05 * 0.98) - 1.0},
        name="annual_return",
    )
    expected.index.name = "year"
    pd.testing.assert_series_equal(
        metrics.annual_returns,
        expected,
        check_index_type=False,
    )
