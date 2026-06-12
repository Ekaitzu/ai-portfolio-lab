"""Historical Simulation page for the Streamlit application."""

from typing import Any

import pandas as pd
import streamlit as st

from ai_portfolio_lab.backtesting import BacktestConfig, run_backtest
from ai_portfolio_lab.data import load_price_history
from ai_portfolio_lab.ui import (
    DEMO_DATA_WARNING,
    EDUCATIONAL_DISCLAIMER,
    annual_returns_to_display_frame,
    build_drawdown_series,
    configure_page,
    empty_state_for,
    format_metric_value,
    format_transactions_frame,
    make_demo_price_frame,
    metric_card,
    metrics_to_display_frame,
    render_banner,
    render_empty_state,
    render_metric_cards,
    render_page_header,
    render_section_header,
    settings_summary_frame,
)


def main() -> None:
    """Render historical simulation results from saved portfolio settings."""
    configure_page("Historical Simulation")
    render_page_header(
        title="Historical Simulation",
        eyebrow="Step 2 - Backtest",
        body=(
            "Load cleaned prices and run a deterministic historical simulation "
            "using the portfolio setup from this session."
        ),
    )
    render_banner("warning", "Educational use only", EDUCATIONAL_DISCLAIMER)

    settings = st.session_state.get("portfolio_settings")
    if settings is None:
        render_empty_state(empty_state_for("historical_simulation"))
        return

    symbols = tuple(settings["symbols"])
    start_date = settings["start_date"]
    end_date = settings["end_date"]
    weights = settings["weights"]
    config = settings["config"]
    if not isinstance(config, BacktestConfig):
        render_banner(
            "error",
            "Saved setup is invalid",
            "Return to Portfolio Setup and save the settings again.",
        )
        return

    render_section_header(
        "Saved Setup",
        "Review the inputs before running the historical simulation.",
    )
    st.dataframe(
        settings_summary_frame(
            symbols=symbols,
            start_date=start_date,
            end_date=end_date,
            weights=weights,
        ),
        hide_index=True,
    )

    if st.button("Run Historical Simulation", type="primary"):
        try:
            prices, used_demo_data = _load_prices(symbols, start_date, end_date)
            result = run_backtest(prices, config)
        except Exception as exc:  # noqa: BLE001
            render_banner("error", "Simulation could not run", str(exc))
            return

        if used_demo_data:
            render_banner("warning", "Demo data fallback", DEMO_DATA_WARNING)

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
        render_banner(
            "warning",
            "Live data loading failed",
            "The app will use artificial demo prices for this run only.",
        )
        st.caption(f"Data loader message: {exc}")
        return make_demo_price_frame(symbols, start_date, end_date), True


def _render_results(result: Any) -> None:
    render_section_header(
        "Simulation Summary",
        "Key portfolio-level outputs from time-weighted returns.",
    )
    render_metric_cards(
        [
            metric_card(
                "Final value",
                float(result.portfolio_values.iloc[-1]),
                style="currency",
                caption="Ending account value",
            ),
            metric_card(
                "CAGR",
                format_metric_value("CAGR", result.metrics.cagr),
                caption="Calendar-year growth rate",
            ),
            metric_card(
                "Max drawdown",
                format_metric_value("Max Drawdown", result.metrics.max_drawdown),
                caption="From time-weighted returns",
            ),
            metric_card(
                "Sharpe ratio",
                format_metric_value("Sharpe Ratio", result.metrics.sharpe_ratio),
                caption="Simple-return estimate",
            ),
        ]
    )

    chart_tab, table_tab, transaction_tab = st.tabs(
        ["Charts", "Tables", "Transactions"]
    )
    with chart_tab:
        render_section_header("Portfolio Value", "Account value over time.")
        values = result.portfolio_values.rename("Portfolio").to_frame()
        if result.benchmark_values is not None:
            values["Benchmark"] = result.benchmark_values
        st.line_chart(values)

        render_section_header(
            "Drawdown",
            "Calculated from time-weighted returns, not cash flows.",
        )
        st.line_chart(build_drawdown_series(result.returns))

    with table_tab:
        left, right = st.columns(2)
        with left:
            render_section_header("Metrics")
            st.dataframe(metrics_to_display_frame(result.metrics), hide_index=True)
        with right:
            render_section_header("Annual Returns")
            st.dataframe(
                annual_returns_to_display_frame(result.metrics),
                hide_index=True,
            )
        render_section_header("Realized Weights")
        st.line_chart(result.weights)
        st.dataframe(result.weights.style.format("{:.2%}"))

    with transaction_tab:
        render_section_header("Transaction Log")
        if result.transactions.empty:
            st.info("No transactions were logged.")
        else:
            st.dataframe(
                format_transactions_frame(result.transactions),
                hide_index=True,
            )


if __name__ == "__main__":
    main()
