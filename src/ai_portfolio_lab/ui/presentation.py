"""Presentation helpers for displaying backtest outputs."""

import pandas as pd

from ai_portfolio_lab.backtesting import PortfolioMetrics

_PERCENT_METRICS = {
    "CAGR",
    "Annualized Volatility",
    "Max Drawdown",
}
_RATIO_METRICS = {
    "Sharpe Ratio",
    "Sortino Ratio",
    "Calmar Ratio",
}


def format_metric_value(name: str, value: float) -> str:
    """Format a metric value for display."""
    if name in _PERCENT_METRICS:
        return f"{value:.2%}"
    if name in _RATIO_METRICS:
        return f"{value:.2f}"
    return f"{value:,.2f}"


def metrics_to_display_frame(metrics: PortfolioMetrics) -> pd.DataFrame:
    """Convert required portfolio metrics into a display table."""
    rows = [
        ("CAGR", metrics.cagr),
        ("Annualized Volatility", metrics.annualized_volatility),
        ("Max Drawdown", metrics.max_drawdown),
        ("Sharpe Ratio", metrics.sharpe_ratio),
        ("Sortino Ratio", metrics.sortino_ratio),
        ("Calmar Ratio", metrics.calmar_ratio),
    ]
    return pd.DataFrame(
        {
            "Metric": [name for name, _ in rows],
            "Value": [format_metric_value(name, value) for name, value in rows],
        }
    )


def annual_returns_to_display_frame(metrics: PortfolioMetrics) -> pd.DataFrame:
    """Convert annual returns into a display table."""
    frame = metrics.annual_returns.rename("Annual Return").reset_index()
    frame["Annual Return"] = frame["Annual Return"].map(lambda value: f"{value:.2%}")
    frame = frame.rename(columns={"year": "Year"})
    return frame


def build_drawdown_series(returns: pd.Series) -> pd.Series:
    """Build a drawdown series from time-weighted returns.

    The input must be investment returns from the backtesting engine, not raw
    account values, so external cash flows do not distort the chart.
    """
    clean_returns = returns.astype(float)
    cumulative = (1.0 + clean_returns).cumprod()
    drawdown = cumulative / cumulative.cummax() - 1.0
    drawdown.name = "drawdown"
    return drawdown.astype(float)
