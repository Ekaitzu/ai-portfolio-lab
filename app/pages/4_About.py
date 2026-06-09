"""About page for the Streamlit MVP."""

import streamlit as st

from ai_portfolio_lab.core import get_app_metadata


def main() -> None:
    """Render educational context and limitations."""
    metadata = get_app_metadata()

    st.set_page_config(page_title="About", layout="wide")
    st.title("About AI Portfolio Lab")
    st.caption(f"Version {metadata.version}")

    st.warning(
        "AI Portfolio Lab is educational software. It is not financial advice, "
        "a broker integration, or an automatic trading system."
    )

    st.subheader("Current MVP")
    st.markdown(
        """
        - Uses existing data loading, validation, and caching helpers.
        - Uses the deterministic fractional-share backtesting engine.
        - Displays required portfolio metrics and educational risk views.
        - Falls back to clearly labeled artificial demo prices if live data fails.
        """
    )

    st.subheader("Limitations")
    st.markdown(
        """
        - Backtests use simplified close-price execution.
        - Fractional shares are assumed.
        - Taxes, slippage, bid/ask spreads, broker execution, and cash interest
          are not modeled.
        - Risk analysis is approximate and educational, not institutional-grade.
        - Demo prices are artificial and are only for app demonstration.
        - Outputs should not be interpreted as recommendations.
        """
    )


if __name__ == "__main__":
    main()
