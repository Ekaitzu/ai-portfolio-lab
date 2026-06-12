"""Risk Dashboard page for the Streamlit application."""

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
from ai_portfolio_lab.ui import (
    DEMO_DATA_WARNING,
    EDUCATIONAL_DISCLAIMER,
    configure_page,
    empty_state_for,
    format_concentration_frame,
    format_drawdown_periods_frame,
    format_exposure_frame,
    format_return_periods_frame,
    format_stress_results_frame,
    metric_card,
    render_banner,
    render_empty_state,
    render_metric_cards,
    render_page_header,
    render_section_header,
)


def main() -> None:
    """Render risk views from the latest saved backtest result."""
    configure_page("Risk Dashboard")
    render_page_header(
        title="Risk Dashboard",
        eyebrow="Step 3 - Scenario analysis",
        body=(
            "Review drawdowns, difficult periods, rolling risk, stress scenarios, "
            "and approximate exposure for the latest historical simulation."
        ),
    )
    render_banner("warning", "Educational use only", EDUCATIONAL_DISCLAIMER)

    result = st.session_state.get("latest_backtest_result")
    prices = st.session_state.get("latest_prices")
    settings = st.session_state.get("latest_settings")
    used_demo_data = bool(st.session_state.get("latest_used_demo_data", False))

    if not isinstance(result, BacktestResult) or not isinstance(prices, pd.DataFrame):
        render_empty_state(empty_state_for("risk_dashboard"))
        return
    if not isinstance(settings, dict):
        render_banner(
            "error",
            "Settings are missing",
            "Return to Portfolio Setup and run a historical simulation again.",
        )
        return

    if used_demo_data:
        render_banner("warning", "Demo data fallback", DEMO_DATA_WARNING)

    weights = _extract_weights(settings)
    benchmark_symbol = _extract_benchmark_symbol(settings)

    drawdown_tab, rolling_tab, stress_tab, exposure_tab = st.tabs(
        ["Drawdowns", "Rolling Risk", "Stress Scenarios", "Exposure"]
    )
    with drawdown_tab:
        _render_drawdowns(result)
        _render_worst_periods(result)
    with rolling_tab:
        _render_rolling_metrics(result, prices, benchmark_symbol)
    with stress_tab:
        _render_stress_tests(weights)
    with exposure_tab:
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
    render_section_header(
        "Drawdown Analysis",
        "Drawdowns use time-weighted returns so cash flows do not distort the chart.",
    )
    drawdown = calculate_drawdown_series(result.returns)
    st.line_chart(drawdown)

    max_period = get_max_drawdown_period(result.returns)
    render_metric_cards(
        [
            metric_card("Max drawdown", max_period.depth, style="percent"),
            metric_card(
                "Trough",
                max_period.trough.strftime("%Y-%m-%d"),
                caption="Deepest point",
            ),
            metric_card(
                "Duration",
                max_period.duration_days,
                style="integer",
                caption="Calendar days",
            ),
        ],
        columns=3,
    )
    if max_period.recovered and max_period.recovery is not None:
        st.caption(f"Recovered on {max_period.recovery.strftime('%Y-%m-%d')}.")
    else:
        st.caption("The max drawdown period had not recovered by the final date.")

    top_periods = get_top_drawdown_periods(result.returns)
    render_section_header("Top Drawdown Periods")
    if top_periods.empty:
        st.info("No drawdown periods were found.")
    else:
        st.dataframe(format_drawdown_periods_frame(top_periods), hide_index=True)


def _render_worst_periods(result: BacktestResult) -> None:
    render_section_header(
        "Worst Periods",
        "Monthly and yearly periods are compounded from time-weighted returns.",
    )
    left, right = st.columns(2)
    with left:
        st.write("Worst Months")
        st.dataframe(
            format_return_periods_frame(get_worst_months(result.returns)),
            hide_index=True,
        )
    with right:
        st.write("Worst Years")
        st.dataframe(
            format_return_periods_frame(get_worst_years(result.returns)),
            hide_index=True,
        )


def _render_rolling_metrics(
    result: BacktestResult,
    prices: pd.DataFrame,
    benchmark_symbol: str | None,
) -> None:
    render_section_header(
        "Rolling Risk",
        "Rolling views show how risk estimates evolve through the simulation.",
    )
    window = int(st.selectbox("Rolling window", options=[63, 252], index=0))

    rolling_volatility = calculate_rolling_volatility(result.returns, window=window)
    st.write("Rolling Annualized Volatility")
    st.line_chart(rolling_volatility)

    if benchmark_symbol is None:
        st.caption("Choose a benchmark in Portfolio Setup to view rolling correlation.")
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
    render_section_header(
        "Stress Scenarios",
        "Transparent deterministic shocks for educational scenario analysis.",
    )
    if not weights:
        st.info("Target weights are unavailable for stress scenarios.")
        return

    scenarios = get_default_stress_scenarios()
    stress_results = run_stress_tests(weights, scenarios)
    st.dataframe(format_stress_results_frame(stress_results), hide_index=True)
    st.caption("Stress scenarios are deterministic shocks, not forecasts.")


def _render_exposure(weights: dict[str, float]) -> None:
    render_section_header(
        "Exposure And Concentration",
        "Approximate educational classifications for the selected assets.",
    )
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
            st.dataframe(format_exposure_frame(exposure), hide_index=True)
            st.bar_chart(exposure.set_index("group"))

    with tabs[3]:
        st.dataframe(format_concentration_frame(calculate_concentration(weights)))

    st.caption("Exposure metadata is approximate and educational.")


if __name__ == "__main__":
    main()
