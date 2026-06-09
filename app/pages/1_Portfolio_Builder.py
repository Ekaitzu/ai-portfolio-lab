"""Portfolio Builder page for the Streamlit MVP."""

from datetime import date

import streamlit as st

from ai_portfolio_lab.data import DEFAULT_ASSETS
from ai_portfolio_lab.ui import (
    build_backtest_config,
    normalize_percentage_inputs,
    validate_date_range,
    validate_weight_inputs,
)

DEFAULT_SELECTED_ASSETS = ("SPY", "QQQ", "GLD", "TLT")


def main() -> None:
    """Render portfolio input controls and store validated settings."""
    st.set_page_config(page_title="Portfolio Builder", layout="wide")
    st.title("Portfolio Builder")
    st.warning(
        "Educational tool only. These inputs do not create recommendations or "
        "trading instructions."
    )

    selected_assets = st.multiselect(
        "Example assets",
        options=list(DEFAULT_ASSETS),
        default=list(DEFAULT_SELECTED_ASSETS),
    )

    weights_percent: dict[str, float] = {}
    if selected_assets:
        st.subheader("Target Weights")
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

    st.subheader("Backtest Inputs")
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
            st.error(str(exc))
            return

        st.session_state["portfolio_settings"] = {
            "symbols": tuple(selected_assets),
            "start_date": start_date,
            "end_date": end_date,
            "weights": validated_weights,
            "config": config,
        }
        st.success("Settings saved for the backtest page.")

    st.caption(
        "Weights are validated before a backtest can run. The app does not "
        "suggest or rank portfolios."
    )


if __name__ == "__main__":
    main()
