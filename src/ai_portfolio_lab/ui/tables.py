"""Table formatting helpers for Streamlit display."""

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


def strategy_comparison_to_display_frame(comparison: pd.DataFrame) -> pd.DataFrame:
    """Format a strategy comparison table for display."""
    column_names = {
        "strategy": "Strategy",
        "final_value": "Final Value",
        "total_return": "Total Return",
        "cagr": "CAGR",
        "annualized_volatility": "Annualized Volatility",
        "max_drawdown": "Max Drawdown",
        "sharpe_ratio": "Sharpe Ratio",
        "sortino_ratio": "Sortino Ratio",
        "calmar_ratio": "Calmar Ratio",
        "transaction_costs": "Transaction Costs",
    }
    display = comparison.loc[:, list(column_names)].rename(columns=column_names)
    money_columns = {"Final Value", "Transaction Costs"}
    percent_columns = {
        "Total Return",
        "CAGR",
        "Annualized Volatility",
        "Max Drawdown",
    }
    ratio_columns = {"Sharpe Ratio", "Sortino Ratio", "Calmar Ratio"}

    for column in money_columns:
        display[column] = display[column].map(lambda value: f"${float(value):,.2f}")
    for column in percent_columns:
        display[column] = display[column].map(lambda value: f"{float(value):.2%}")
    for column in ratio_columns:
        display[column] = display[column].map(lambda value: f"{float(value):.2f}")
    return display


def format_drawdown_periods_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Format drawdown period data for display."""
    display = frame.copy()
    for column in ("start", "trough", "recovery"):
        if column in display.columns:
            display[column] = display[column].map(_format_optional_date)
    if "depth" in display.columns:
        display["depth"] = display["depth"].map(_format_percent)
    return display


def format_return_periods_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Format period return data for display."""
    display = frame.copy()
    if "return" in display.columns:
        display["return"] = display["return"].map(_format_percent)
    return display


def format_stress_results_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Format stress scenario results for display."""
    display = frame.copy()
    percent_columns = [
        "portfolio_impact",
        *[column for column in display.columns if column.endswith("_shock")],
    ]
    for column in percent_columns:
        if column in display.columns:
            display[column] = display[column].map(_format_percent)
    return display


def format_exposure_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Format exposure aggregation data for display."""
    display = frame.copy()
    if "weight" in display.columns:
        display["weight"] = display["weight"].map(_format_percent)
    return display


def format_concentration_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Format concentration data for display."""
    display = frame.copy()
    for column in ("weight", "cumulative_weight"):
        if column in display.columns:
            display[column] = display[column].map(_format_percent)
    return display


def format_transactions_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Format transaction log data for display."""
    display = frame.copy()
    for column in ("trade_value", "cost"):
        if column in display.columns:
            display[column] = display[column].map(lambda value: f"${float(value):,.2f}")
    for column in ("shares_delta", "price"):
        if column in display.columns:
            display[column] = display[column].map(lambda value: f"{float(value):,.4f}")
    return display


def _format_percent(value: float) -> str:
    return f"{float(value):.2%}"


def _format_optional_date(value: object) -> str:
    text = str(value)
    if value is None or text in {"", "NaT", "nan", "None"}:
        return ""
    return pd.Timestamp(text).strftime("%Y-%m-%d")
