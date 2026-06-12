import pandas as pd

from ai_portfolio_lab.backtesting import PortfolioMetrics
from ai_portfolio_lab.ui.presentation import (
    annual_returns_to_display_frame,
    build_drawdown_series,
    format_metric_value,
    metrics_to_display_frame,
    strategy_comparison_to_display_frame,
)


def _metrics() -> PortfolioMetrics:
    annual_returns = pd.Series({2023: 0.10, 2024: -0.05}, name="annual_return")
    annual_returns.index.name = "year"
    return PortfolioMetrics(
        cagr=0.1234,
        annualized_volatility=0.2345,
        max_drawdown=-0.1111,
        sharpe_ratio=1.234,
        sortino_ratio=1.567,
        calmar_ratio=0.987,
        annual_returns=annual_returns,
    )


def test_format_metric_value_formats_percent_and_ratio_metrics() -> None:
    assert format_metric_value("CAGR", 0.1234) == "12.34%"
    assert format_metric_value("Sharpe Ratio", 1.234) == "1.23"


def test_metrics_to_display_frame_contains_required_metrics() -> None:
    frame = metrics_to_display_frame(_metrics())

    assert list(frame.columns) == ["Metric", "Value"]
    assert frame["Metric"].tolist() == [
        "CAGR",
        "Annualized Volatility",
        "Max Drawdown",
        "Sharpe Ratio",
        "Sortino Ratio",
        "Calmar Ratio",
    ]


def test_annual_returns_to_display_frame_formats_returns() -> None:
    frame = annual_returns_to_display_frame(_metrics())

    assert list(frame.columns) == ["Year", "Annual Return"]
    assert frame["Annual Return"].tolist() == ["10.00%", "-5.00%"]


def test_build_drawdown_series_uses_time_weighted_returns() -> None:
    returns = pd.Series(
        [0.0, 0.10, -0.20, 0.05],
        index=pd.date_range("2024-01-01", periods=4, freq="D", name="date"),
    )

    drawdown = build_drawdown_series(returns)

    expected = pd.Series(
        [0.0, 0.0, -0.20, -0.16],
        index=returns.index,
        name="drawdown",
    )
    pd.testing.assert_series_equal(drawdown, expected)


def test_build_drawdown_series_is_not_improved_by_contributions() -> None:
    returns = pd.Series(
        [0.0, 0.0, 0.0],
        index=pd.date_range("2024-01-31", periods=3, freq="ME", name="date"),
    )

    drawdown = build_drawdown_series(returns)

    assert drawdown.tolist() == [0.0, 0.0, 0.0]


def test_strategy_comparison_to_display_frame_formats_values() -> None:
    comparison = pd.DataFrame(
        {
            "strategy": ["Buy & Hold"],
            "final_value": [1234.5],
            "total_return": [0.2345],
            "cagr": [0.10],
            "annualized_volatility": [0.20],
            "max_drawdown": [-0.15],
            "sharpe_ratio": [1.234],
            "sortino_ratio": [1.567],
            "calmar_ratio": [0.667],
            "transaction_costs": [12.3],
        }
    )

    display = strategy_comparison_to_display_frame(comparison)

    assert list(display.columns) == [
        "Strategy",
        "Final Value",
        "Total Return",
        "CAGR",
        "Annualized Volatility",
        "Max Drawdown",
        "Sharpe Ratio",
        "Sortino Ratio",
        "Calmar Ratio",
        "Transaction Costs",
    ]
    assert display.loc[0, "Final Value"] == "$1,234.50"
    assert display.loc[0, "Total Return"] == "23.45%"
    assert display.loc[0, "Sharpe Ratio"] == "1.23"
