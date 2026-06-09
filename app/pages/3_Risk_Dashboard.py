"""Risk Dashboard page for the Streamlit MVP."""

from typing import Any

import pandas as pd
import streamlit as st

from ai_portfolio_lab.backtesting import BacktestConfig, BacktestResult
from ai_portfolio_lab.risk import (
    aggregate_exposure,
    calculate_asset_returns,
    calculate_concentration,
    calculate_drawdown_series,
    calculate_rolling_correlation,
    calculate_rolling_volatility,
    get_default_stress_scenarios,
    get_max_drawdown_period,
    get_top_drawdown_periods,
    get_worst_months,
    get_worst_years,
    run_stress_tests,
)


def main() -> None:
    """Render risk views from the latest saved backtest result."""
    st.set_page_config(page_title="Risk Dashboard", layout="wide")
    st.title("Risk Dashboard")
    st.warning(
        "Educational risk analysis only. This page is not financial advice and "
        "does not provide trading instructions."
    )

    result = st.session_state.get("latest_backtest_result")
    prices = st.session_state.get("latest_prices")
    settings = st.session_state.get("latest_settings")
    used_demo_data = bool(st.session_state.get("latest_used_demo_data", False))

    if not isinstance(result, BacktestResult) or not isinstance(prices, pd.DataFrame):
        st.info("Run a backtest first, then return here to review risk views.")
        return
    if not isinstance(settings, dict):
        st.info(
            "Backtest settings are missing. Save settings and run a backtest again."
        )
        return

    if used_demo_data:
        st.warning(
            "Demo data was used for the latest backtest. Prices are artificial, "
            "not real market history, and outputs are only for app demonstration."
        )

    weights = _extract_weights(settings)
    benchmark_symbol = _extract_benchmark_symbol(settings)

    _render_drawdowns(result)
    _render_worst_periods(result)
    _render_rolling_metrics(result, prices, benchmark_symbol)
    _render_stress_tests(weights)
    _render_exposure(weights)


def _extract_weights(settings: dict[str, Any]) -> dict[str, float]:
    weights = settings.get("weights")
    if isinstance(weights, dict):
        return {str(asset): float(weight) for asset, weight in weights.items()}

    config = settings.get("config")
    if isinstance(config, BacktestConfig):
        return dict(config.target_weights.weights)

    return {}


def _extract_benchmark_symbol(settings: dict[str, Any]) -> str | None:
    config = settings.get("config")
    if isinstance(config, BacktestConfig):
        return config.benchmark_symbol
    return None


def _render_drawdowns(result: BacktestResult) -> None:
    st.subheader("Drawdowns")
    drawdown = calculate_drawdown_series(result.returns)
    st.line_chart(drawdown)
    st.caption("Drawdown is based on time-weighted returns, not account cash flows.")

    max_period = get_max_drawdown_period(result.returns)
    left, middle, right = st.columns(3)
    left.metric("Max drawdown", _format_percent(max_period.depth))
    middle.metric("Trough", _format_date(max_period.trough))
    right.metric("Duration", f"{max_period.duration_days} days")
    if max_period.recovered and max_period.recovery is not None:
        st.caption(f"Recovered on {_format_date(max_period.recovery)}.")
    else:
        st.caption("The max drawdown period had not recovered by the final date.")

    top_periods = get_top_drawdown_periods(result.returns)
    st.subheader("Top Drawdown Periods")
    if top_periods.empty:
        st.info("No drawdown periods were found.")
    else:
        st.dataframe(_format_drawdown_periods(top_periods), hide_index=True)


def _render_worst_periods(result: BacktestResult) -> None:
    st.subheader("Worst Periods")
    left, right = st.columns(2)
    with left:
        st.write("Worst Months")
        st.dataframe(
            _format_return_periods(get_worst_months(result.returns)),
            hide_index=True,
        )
    with right:
        st.write("Worst Years")
        st.dataframe(
            _format_return_periods(get_worst_years(result.returns)),
            hide_index=True,
        )


def _render_rolling_metrics(
    result: BacktestResult,
    prices: pd.DataFrame,
    benchmark_symbol: str | None,
) -> None:
    st.subheader("Rolling Metrics")
    window = int(st.selectbox("Rolling window", options=[63, 252], index=0))

    rolling_volatility = calculate_rolling_volatility(result.returns, window=window)
    st.write("Rolling Annualized Volatility")
    st.line_chart(rolling_volatility)

    if benchmark_symbol is None:
        st.caption(
            "Choose a benchmark in Portfolio Builder to view rolling correlation."
        )
        return
    if benchmark_symbol not in prices.columns:
        st.caption("Benchmark prices are unavailable for rolling correlation.")
        return

    benchmark_returns = calculate_asset_returns(prices)[benchmark_symbol]
    rolling_correlation = calculate_rolling_correlation(
        result.returns,
        benchmark_returns,
        window=window,
    )
    st.write(f"Rolling Correlation vs {benchmark_symbol}")
    st.line_chart(rolling_correlation)


def _render_stress_tests(weights: dict[str, float]) -> None:
    st.subheader("Stress Scenarios")
    if not weights:
        st.info("Target weights are unavailable for stress scenarios.")
        return

    scenarios = get_default_stress_scenarios()
    stress_results = run_stress_tests(weights, scenarios)
    st.dataframe(_format_stress_results(stress_results), hide_index=True)
    st.caption("Stress scenarios are deterministic shocks, not forecasts.")


def _render_exposure(weights: dict[str, float]) -> None:
    st.subheader("Exposure And Concentration")
    if not weights:
        st.info("Target weights are unavailable for exposure views.")
        return

    tabs = st.tabs(["Asset Class", "Region", "Style", "Concentration"])
    for tab, group_by in zip(
        tabs[:3],
        ("asset_class", "region", "style"),
        strict=True,
    ):
        with tab:
            exposure = aggregate_exposure(weights, group_by=group_by)
            st.dataframe(_format_exposure(exposure), hide_index=True)
            st.bar_chart(exposure.set_index("group"))

    with tabs[3]:
        st.dataframe(_format_concentration(calculate_concentration(weights)))

    st.caption("Exposure metadata is approximate and educational.")


def _format_percent(value: float) -> str:
    return f"{value:.2%}"


def _format_date(value: pd.Timestamp) -> str:
    return value.strftime("%Y-%m-%d")


def _format_drawdown_periods(frame: pd.DataFrame) -> pd.DataFrame:
    display = frame.copy()
    for column in ("start", "trough", "recovery"):
        if column in display.columns:
            display[column] = display[column].map(
                lambda value: (
                    "" if pd.isna(value) else _format_date(pd.Timestamp(value))
                )
            )
    if "depth" in display.columns:
        display["depth"] = display["depth"].map(_format_percent)
    return display


def _format_return_periods(frame: pd.DataFrame) -> pd.DataFrame:
    display = frame.copy()
    if "return" in display.columns:
        display["return"] = display["return"].map(_format_percent)
    return display


def _format_stress_results(frame: pd.DataFrame) -> pd.DataFrame:
    display = frame.copy()
    percent_columns = [
        "portfolio_impact",
        *[column for column in display.columns if column.endswith("_shock")],
    ]
    for column in percent_columns:
        if column in display.columns:
            display[column] = display[column].map(_format_percent)
    return display


def _format_exposure(frame: pd.DataFrame) -> pd.DataFrame:
    frame = frame.copy()
    frame["weight"] = frame["weight"].map(_format_percent)
    return frame


def _format_concentration(frame: pd.DataFrame) -> pd.DataFrame:
    display = frame.copy()
    for column in ("weight", "cumulative_weight"):
        if column in display.columns:
            display[column] = display[column].map(_format_percent)
    return display


if __name__ == "__main__":
    main()
