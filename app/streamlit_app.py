"""Streamlit home page for AI Portfolio Lab."""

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
    render_workflow_cards,
)


def main() -> None:
    """Render the Streamlit product home page."""
    metadata = get_app_metadata()

    configure_page(metadata.name)
    render_page_header(
        title="AI Portfolio Lab",
        eyebrow=f"Portfolio laboratory - Version {metadata.version}",
        body=(
            "Explore historical simulations, risk views, and simple strategy "
            "comparisons in a focused educational workspace."
        ),
    )

    render_banner("warning", "Educational use only", EDUCATIONAL_DISCLAIMER)
    render_banner(
        "info",
        "Legacy UI",
        (
            "The FastAPI + Next.js web app is the primary v1.0 experience. "
            "This Streamlit interface remains available during migration cleanup."
        ),
    )

    render_section_header(
        "Workflow",
        (
            "Move through setup, historical simulation, risk review, "
            "and strategy comparison."
        ),
    )
    render_workflow_cards(
        [
            (
                "1. Portfolio Setup",
                "Choose example assets, weights, dates, cash flows, and benchmark.",
            ),
            (
                "2. Historical Simulation",
                "Run a deterministic close-price simulation and review results.",
            ),
            (
                "3. Risk Dashboard",
                "Inspect drawdowns, rolling risk, stress scenarios, and exposure.",
            ),
            (
                "4. Strategy Lab",
                "Compare simple educational strategies using existing price data.",
            ),
        ]
    )

    render_section_header("Product Boundaries", "What this lab does and does not do.")
    left, right = st.columns(2)
    with left:
        render_banner("info", "Simulation model", SIMPLIFIED_EXECUTION_NOTE)
    with right:
        render_banner("info", "Interpretation", NO_RECOMMENDATIONS_NOTE)

    render_section_header("Quick Start", "Use the sidebar to begin.")
    st.page_link("pages/1_Portfolio_Setup.py", label="Open Portfolio Setup")
    st.page_link(
        "pages/2_Historical_Simulation.py",
        label="Open Historical Simulation",
    )


if __name__ == "__main__":
    main()
