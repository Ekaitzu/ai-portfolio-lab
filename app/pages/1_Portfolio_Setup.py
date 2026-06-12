"""Portfolio Setup page for the Streamlit application."""

from datetime import date

import streamlit as st

from ai_portfolio_lab.data import DEFAULT_ASSETS
from ai_portfolio_lab.ui import (
    EDUCATIONAL_DISCLAIMER,
    build_backtest_config,
    configure_page,
    empty_state_for,
    normalize_percentage_inputs,
    render_banner,
    render_empty_state,
    render_metric_cards,
    render_page_header,
    render_section_header,
    settings_summary_frame,
    validate_date_range,
    validate_weight_inputs,
    weight_summary_card,
)

DEFAULT_SELECTED_ASSETS = ("SPY", "QQQ", "GLD", "TLT")


def main() -> None:
    """Render portfolio setup controls and store validated settings."""
    configure_page("Portfolio Setup")
    render_page_header(
        title="Portfolio Setup",
        eyebrow="Step 1 - Inputs",
        body=(
            "Create an educational portfolio setup with example assets, target "
            "weights, simulation dates, and basic cash-flow assumptions."
        ),
    )
    render_banner("warning", "Educational use only", EDUCATIONAL_DISCLAIMER)

    render_section_header(
        "Assets",
        "Select example assets to include in the historical simulation.",
    )
    selected_assets = st.multiselect(
        "Example assets",
        options=list(DEFAULT_ASSETS),
        default=list(DEFAULT_SELECTED_ASSETS),
    )
    if not selected_assets:
        render_empty_state(empty_state_for("portfolio_setup"))
        return

    weights_percent = _render_weight_inputs(selected_assets)
    (
        start_date,
        end_date,
        initial_capital,
        monthly_contribution,
        monthly_withdrawal,
        transaction_cost_percent,
        rebalance_frequency,
        benchmark_choice,
    ) = _render_simulation_inputs(selected_assets)

    render_section_header(
        "Review And Save",
        "Weights must total 100% before the setup can be used by other pages.",
    )
    render_metric_cards([weight_summary_card(weights_percent)], columns=1)

    if st.button("Save Settings", type="primary"):
        try:
            validate_date_range(start_date, end_date)
            decimal_weights, transaction_cost_rate = normalize_percentage_inputs(
                weights_percent,
                transaction_cost_percent,
            )
            validated_weights = validate_weight_inputs(decimal_weights)
            benchmark_symbol = (
                None if benchmark_choice == "None" else str(benchmark_choice)
            )
            config = build_backtest_config(
                initial_capital=initial_capital,
                weights=validated_weights,
                rebalance_frequency=rebalance_frequency,  # type: ignore[arg-type]
                monthly_contribution=monthly_contribution,
                monthly_withdrawal=monthly_withdrawal,
                transaction_cost_rate=transaction_cost_rate,
                benchmark_symbol=benchmark_symbol,
            )
        except ValueError as exc:
            render_banner("error", "Setup needs attention", str(exc))
            return

        st.session_state["portfolio_settings"] = {
            "symbols": tuple(selected_assets),
            "start_date": start_date,
            "end_date": end_date,
            "weights": validated_weights,
            "config": config,
        }
        render_banner(
            "success",
            "Setup saved",
            "Use Historical Simulation to load prices and run the portfolio lab.",
        )
        st.dataframe(
            settings_summary_frame(
                symbols=tuple(selected_assets),
                start_date=start_date,
                end_date=end_date,
                weights=validated_weights,
            ),
            hide_index=True,
        )


def _render_weight_inputs(selected_assets: list[str]) -> dict[str, float]:
    render_section_header(
        "Target Weights",
        "Enter educational target weights as percentages.",
    )
    weights_percent: dict[str, float] = {}
    default_weight = round(100.0 / len(selected_assets), 4)
    columns = st.columns(min(len(selected_assets), 4))
    for index, asset in enumerate(selected_assets):
        with columns[index % len(columns)]:
            weights_percent[asset] = st.number_input(
                f"{asset} weight (%)",
                min_value=0.0,
                max_value=100.0,
                value=default_weight,
                step=1.0,
                format="%.4f",
            )
    return weights_percent


def _render_simulation_inputs(
    selected_assets: list[str],
) -> tuple[object, object, float, float, float, float, str, str]:
    render_section_header(
        "Simulation Assumptions",
        "Set the historical period, capital, cash flows, rebalancing, and benchmark.",
    )
    left, right = st.columns(2)
    with left:
        start_date = st.date_input("Start date", value=date(2019, 1, 1))
        initial_capital = st.number_input(
            "Initial capital",
            min_value=1.0,
            value=10_000.0,
            step=500.0,
        )
        monthly_contribution = st.number_input(
            "Monthly contribution",
            min_value=0.0,
            value=0.0,
            step=100.0,
        )
    with right:
        end_date = st.date_input("End date", value=date.today())
        monthly_withdrawal = st.number_input(
            "Monthly withdrawal",
            min_value=0.0,
            value=0.0,
            step=100.0,
        )
        transaction_cost_percent = st.number_input(
            "Transaction cost (%)",
            min_value=0.0,
            value=0.0,
            step=0.01,
            format="%.4f",
        )

    rebalance_frequency = st.selectbox(
        "Rebalance frequency",
        options=["none", "monthly", "quarterly", "yearly"],
        index=0,
    )
    benchmark_options = ["None", *selected_assets]
    benchmark_choice = st.selectbox("Benchmark", options=benchmark_options, index=0)
    return (
        start_date,
        end_date,
        float(initial_capital),
        float(monthly_contribution),
        float(monthly_withdrawal),
        float(transaction_cost_percent),
        str(rebalance_frequency),
        str(benchmark_choice),
    )


if __name__ == "__main__":
    main()
