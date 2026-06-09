"""Backtest page for the Streamlit MVP."""

from typing import Any

import pandas as pd
import streamlit as st

from ai_portfolio_lab.backtesting import BacktestConfig, run_backtest
from ai_portfolio_lab.data import load_price_history
from ai_portfolio_lab.ui import (
    annual_returns_to_display_frame,
    build_drawdown_series,
    make_demo_price_frame,
    metrics_to_display_frame,
)


def main() -> None:
    """Render backtest results from saved portfolio settings."""
    st.set_page_config(page_title="Backtest", layout="wide")
    st.title("Backtest")
    st.warning(
        "Educational tool only. Results are not financial advice and are not "
        "performance promises."
    )

    settings = st.session_state.get("portfolio_settings")
    if settings is None:
        st.info("Save portfolio settings on the Portfolio Builder page first.")
        return

    symbols = tuple(settings["symbols"])
    start_date = settings["start_date"]
    end_date = settings["end_date"]
    config = settings["config"]
    if not isinstance(config, BacktestConfig):
        st.error("Saved settings are invalid. Please save the portfolio again.")
        return

    _render_settings_summary(settings)

    if st.button("Run Backtest", type="primary"):
        try:
            prices, used_demo_data = _load_prices(symbols, start_date, end_date)
            result = run_backtest(prices, config)
        except Exception as exc:  # noqa: BLE001
            st.error(f"Backtest could not run: {exc}")
            return

        if used_demo_data:
            st.warning(
                "Demo data is active. Prices are artificial, results are not real "
                "market history, and output is only for app demonstration."
            )

        st.session_state["latest_backtest_result"] = result
        st.session_state["latest_prices"] = prices
        st.session_state["latest_settings"] = settings
        st.session_state["latest_used_demo_data"] = used_demo_data

        _render_results(result)


def _load_prices(
    symbols: tuple[str, ...],
    start_date: object,
    end_date: object,
) -> tuple[pd.DataFrame, bool]:
    try:
        return (
            load_price_history(
                symbols=symbols,
                start=start_date,
                end=end_date,
                use_cache=True,
            ),
            False,
        )
    except Exception as exc:  # noqa: BLE001
        st.warning(
            "Live data loading failed. The app will use artificial demo prices "
            "for this run only."
        )
        st.caption(f"Data loader message: {exc}")
        return make_demo_price_frame(symbols, start_date, end_date), True


def _render_settings_summary(settings: dict[str, Any]) -> None:
    st.subheader("Saved Settings")
    weights = settings["weights"]
    weight_text = ", ".join(
        f"{asset}: {weight:.2%}" for asset, weight in weights.items()
    )
    st.write(f"Assets: {', '.join(settings['symbols'])}")
    st.write(f"Weights: {weight_text}")
    st.write(f"Date range: {settings['start_date']} to {settings['end_date']}")


def _render_results(result: Any) -> None:
    st.subheader("Portfolio Value")
    values = result.portfolio_values.rename("Portfolio").to_frame()
    if result.benchmark_values is not None:
        values["Benchmark"] = result.benchmark_values
    st.line_chart(values)

    st.subheader("Drawdown")
    drawdown = build_drawdown_series(result.returns)
    st.line_chart(drawdown)
    st.caption("Drawdown is calculated from time-weighted returns, not cash flows.")

    left, right = st.columns(2)
    with left:
        st.subheader("Key Metrics")
        st.dataframe(metrics_to_display_frame(result.metrics), hide_index=True)
    with right:
        st.subheader("Annual Returns")
        st.dataframe(
            annual_returns_to_display_frame(result.metrics),
            hide_index=True,
        )

    st.subheader("Realized Weights")
    st.line_chart(result.weights)
    st.dataframe(result.weights.style.format("{:.2%}"))

    st.subheader("Transaction Log")
    if result.transactions.empty:
        st.info("No transactions were logged.")
    else:
        st.dataframe(result.transactions, hide_index=True)


if __name__ == "__main__":
    main()
