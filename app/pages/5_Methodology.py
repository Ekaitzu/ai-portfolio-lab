"""Methodology page for the Streamlit application."""

import streamlit as st

from ai_portfolio_lab.core import get_app_metadata
from ai_portfolio_lab.ui import (
    EDUCATIONAL_DISCLAIMER,
    NO_RECOMMENDATIONS_NOTE,
    SIMPLIFIED_EXECUTION_NOTE,
    configure_page,
    render_banner,
    render_page_header,
    render_section_header,
)


def main() -> None:
    """Render educational context, methodology, and limitations."""
    metadata = get_app_metadata()

    configure_page("Methodology")
    render_page_header(
        title="Methodology",
        eyebrow=f"Assumptions - Version {metadata.version}",
        body=(
            "A concise guide to how AI Portfolio Lab treats data, simulations, "
            "risk views, and simple strategy comparisons."
        ),
    )
    render_banner("warning", "Educational use only", EDUCATIONAL_DISCLAIMER)

    render_section_header("Data Layer")
    st.markdown(
        """
        - Historical prices are adjusted prices when available.
        - Mixed calendars are aligned by the data layer before simulation.
        - Artificial demo prices are clearly labeled when live loading fails.
        """
    )

    render_section_header("Historical Simulation")
    render_banner("info", "Execution model", SIMPLIFIED_EXECUTION_NOTE)
    st.markdown(
        """
        - External contributions and withdrawals are excluded from time-weighted
          investment returns.
        - Transaction costs remain included as performance drag.
        - No taxes, broker execution, bid/ask spreads, leverage, or shorting are
          modeled.
        """
    )

    render_section_header("Risk And Scenario Analysis")
    st.markdown(
        """
        - Drawdowns and period analysis use time-weighted returns.
        - Stress scenarios are deterministic shocks, not forecasts.
        - Exposure metadata is approximate and educational.
        """
    )

    render_section_header("Strategy Lab")
    st.markdown(
        """
        - Strategy signals use prior observed data before the trade date.
        - Strategy outputs are historical simulations, not predictions.
        - Comparisons are intended for learning about risk/return trade-offs.
        """
    )

    render_section_header("Interpretation")
    render_banner("info", "No recommendations", NO_RECOMMENDATIONS_NOTE)


if __name__ == "__main__":
    main()
