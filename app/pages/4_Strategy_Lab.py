"""Strategy Lab page for educational strategy comparisons."""

import pandas as pd
import streamlit as st

from ai_portfolio_lab.backtesting import BacktestConfig
from ai_portfolio_lab.strategies import (
    StrategyComparisonResult,
    StrategyParameters,
    run_strategy_comparison,
)
from ai_portfolio_lab.ui import (
    DEMO_DATA_WARNING,
    EDUCATIONAL_DISCLAIMER,
    build_strategy_drawdown_frame,
    build_strategy_value_frame,
    configure_page,
    empty_state_for,
    format_transactions_frame,
    metric_card,
    render_banner,
    render_empty_state,
    render_metric_cards,
    render_page_header,
    render_section_header,
    strategy_comparison_to_display_frame,
)

_STRATEGY_LABELS = {
    "Buy & Hold": "buy-and-hold",
    "Periodic Rebalance": "periodic-rebalance",
    "12-Month Momentum": "momentum-12m",
    "Simple Trend Following": "trend-following",
    "Volatility Targeting": "volatility-targeting",
    "Inverse-Volatility": "inverse-volatility",
}
_CASH_REQUIRED = {"trend-following", "volatility-targeting"}


def main() -> None:
    """Render a thin Strategy Lab over package-level strategy helpers."""
    configure_page("Strategy Lab")
    render_page_header(
        title="Strategy Lab",
        eyebrow="Step 4 - Strategy comparison",
        body=(
            "Compare simple educational strategy rules on the latest cleaned "
            "prices and portfolio settings from this session."
        ),
    )
    render_banner("warning", "Educational use only", EDUCATIONAL_DISCLAIMER)

    prices = st.session_state.get("latest_prices")
    settings = st.session_state.get("latest_settings")
    used_demo_data = bool(st.session_state.get("latest_used_demo_data", False))

    if not isinstance(prices, pd.DataFrame) or not isinstance(settings, dict):
        render_empty_state(empty_state_for("strategy_lab"))
        return

    config = settings.get("config")
    if not isinstance(config, BacktestConfig):
        render_banner(
            "error",
            "Settings are invalid",
            "Return to Portfolio Setup and run a historical simulation again.",
        )
        return

    if used_demo_data:
        render_banner("warning", "Demo data fallback", DEMO_DATA_WARNING)

    render_section_header(
        "Strategy Selection",
        (
            "Choose one or more educational rules to compare. "
            "These are not recommendations."
        ),
    )
    selected_labels = st.multiselect(
        "Strategies",
        options=list(_STRATEGY_LABELS),
        default=["Buy & Hold", "Periodic Rebalance", "12-Month Momentum"],
    )
    if not selected_labels:
        st.info("Select at least one strategy to compare.")
        return

    parameters = _render_parameter_controls(prices, selected_labels)
    if parameters is None:
        return

    if st.button("Run Strategy Comparison", type="primary"):
        try:
            comparison = run_strategy_comparison(prices, config, parameters)
        except Exception as exc:  # noqa: BLE001
            st.error(f"Strategy comparison could not run: {exc}")
            return
        _render_comparison(comparison)


def _render_parameter_controls(
    prices: pd.DataFrame,
    selected_labels: list[str],
) -> list[StrategyParameters] | None:
    render_section_header(
        "Parameters",
        "Shared settings keep the comparison simple and inspectable.",
    )
    left, right = st.columns(2)
    with left:
        frequency = st.selectbox(
            "Strategy rebalance frequency",
            options=["monthly", "quarterly", "yearly"],
            index=0,
        )
        momentum_lookback = st.number_input(
            "Momentum lookback sessions",
            min_value=2,
            value=252,
            step=21,
        )
        momentum_top_n = st.number_input(
            "Momentum selected assets",
            min_value=1,
            max_value=max(1, len(prices.columns)),
            value=1,
            step=1,
        )
    with right:
        trend_window = st.number_input(
            "Trend window sessions",
            min_value=2,
            value=200,
            step=10,
        )
        volatility_window = st.number_input(
            "Volatility window sessions",
            min_value=2,
            value=63,
            step=5,
        )
        target_volatility_percent = st.number_input(
            "Target volatility (%)",
            min_value=0.01,
            value=10.0,
            step=0.5,
        )

    cash_options = ["None", *[str(column) for column in prices.columns]]
    default_cash_index = cash_options.index("SHY") if "SHY" in cash_options else 0
    cash_choice = st.selectbox(
        "Cash-like asset for defensive sleeves",
        options=cash_options,
        index=default_cash_index,
    )
    cash_like_asset = None if cash_choice == "None" else str(cash_choice)

    strategy_types = [_STRATEGY_LABELS[label] for label in selected_labels]
    if cash_like_asset is None and any(
        strategy_type in _CASH_REQUIRED for strategy_type in strategy_types
    ):
        st.error(
            "Trend following and volatility targeting require an existing "
            "cash-like asset such as SHY in the latest price data."
        )
        return None

    parameters: list[StrategyParameters] = []
    for strategy_type in strategy_types:
        parameters.append(
            StrategyParameters(
                strategy_type=strategy_type,  # type: ignore[arg-type]
                rebalance_frequency=frequency,  # type: ignore[arg-type]
                lookback_periods=int(momentum_lookback),
                top_n=int(momentum_top_n),
                trend_window=int(trend_window),
                volatility_window=int(volatility_window),
                target_volatility=float(target_volatility_percent) / 100.0,
                cash_like_asset=cash_like_asset,
            )
        )
    return parameters


def _render_comparison(comparison: StrategyComparisonResult) -> None:
    render_section_header(
        "Comparison Summary",
        "Portfolio-level outputs from existing metrics and time-weighted returns.",
    )
    first_run = comparison.runs[0]
    render_metric_cards(
        [
            metric_card("Strategies", len(comparison.runs), style="integer"),
            metric_card(
                "First strategy",
                first_run.name,
                caption="Display order only",
            ),
            metric_card(
                "Final value",
                float(first_run.result.portfolio_values.iloc[-1]),
                style="currency",
                caption=first_run.name,
            ),
        ],
        columns=3,
    )
    st.dataframe(
        strategy_comparison_to_display_frame(comparison.comparison),
        hide_index=True,
    )

    render_section_header("Portfolio Value", "Account value paths by strategy.")
    st.line_chart(build_strategy_value_frame(comparison.runs))

    render_section_header(
        "Drawdown",
        "Drawdown curves are derived from time-weighted returns.",
    )
    st.line_chart(build_strategy_drawdown_frame(comparison.runs))

    render_section_header("Transaction Logs")
    for run in comparison.runs:
        with st.expander(run.name):
            if run.result.transactions.empty:
                st.info("No transactions were logged.")
            else:
                st.dataframe(
                    format_transactions_frame(run.result.transactions),
                    hide_index=True,
                )


if __name__ == "__main__":
    main()
