"""Presentation helpers for displaying backtest outputs."""

import pandas as pd

from ai_portfolio_lab.risk.drawdown import calculate_drawdown_series
from ai_portfolio_lab.strategies import StrategyRun
from ai_portfolio_lab.ui.tables import (
    annual_returns_to_display_frame,
    format_metric_value,
    metrics_to_display_frame,
    strategy_comparison_to_display_frame,
)

__all__ = [
    "annual_returns_to_display_frame",
    "build_drawdown_series",
    "build_strategy_drawdown_frame",
    "build_strategy_value_frame",
    "format_metric_value",
    "metrics_to_display_frame",
    "strategy_comparison_to_display_frame",
]


def build_drawdown_series(returns: pd.Series) -> pd.Series:
    """Build a drawdown series from time-weighted returns.

    The input must be investment returns from the backtesting engine, not raw
    account values, so external cash flows do not distort the chart.
    """
    return calculate_drawdown_series(returns)


def build_strategy_value_frame(runs: tuple[StrategyRun, ...]) -> pd.DataFrame:
    """Build a wide strategy value frame for charting."""
    return pd.concat(
        [run.result.portfolio_values.rename(run.name) for run in runs],
        axis=1,
    )


def build_strategy_drawdown_frame(runs: tuple[StrategyRun, ...]) -> pd.DataFrame:
    """Build a wide strategy drawdown frame from time-weighted returns."""
    drawdowns = [
        calculate_drawdown_series(run.result.returns).rename(run.name) for run in runs
    ]
    return pd.concat(
        drawdowns,
        axis=1,
    )
