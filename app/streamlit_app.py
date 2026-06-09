"""Streamlit home page for AI Portfolio Lab."""

import streamlit as st

from ai_portfolio_lab.core import get_app_metadata


def main() -> None:
    """Render the Streamlit MVP home page."""
    metadata = get_app_metadata()

    st.set_page_config(page_title=metadata.name, layout="wide")
    st.title(metadata.name)
    st.caption(f"Version {metadata.version}")
    st.write(metadata.summary)
    st.warning(
        "Educational tool only. This application is not financial advice and "
        "does not provide recommendations."
    )

    st.subheader("MVP Scope")
    st.markdown(
        """
        - Build a portfolio from example assets and target weights.
        - Load adjusted market prices through the data engine.
        - Run a deterministic educational backtest.
        - Review values, drawdowns, metrics, annual returns, weights, and
          transactions.
        - Review educational risk views after a backtest.
        """
    )
    st.info(
        "Backtests use simplified close-price execution and fractional shares. "
        "Past data and artificial demo data do not imply future results."
    )


if __name__ == "__main__":
    main()
