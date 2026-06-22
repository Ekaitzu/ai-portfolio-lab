"""Shared educational copy for the Streamlit interface."""

from dataclasses import dataclass
from typing import Literal

EmptyStateKind = Literal[
    "portfolio_setup",
    "historical_simulation",
    "risk_dashboard",
    "strategy_lab",
]

EDUCATIONAL_DISCLAIMER = (
    "Educational portfolio laboratory only. This application is not financial "
    "advice and does not provide recommendations or trading instructions."
)
REAL_DATA_ONLY_NOTE = (
    "Historical simulations require validated real market observations from the "
    "configured provider or a verified local cache."
)
SIMPLIFIED_EXECUTION_NOTE = (
    "Historical simulations use simplified close-price execution, fractional "
    "shares, and no taxes, slippage, cash interest, or broker execution model."
)
NO_RECOMMENDATIONS_NOTE = (
    "Use these views to learn about risk/return trade-offs and scenario "
    "analysis, not to choose investments."
)


@dataclass(frozen=True)
class EmptyStateCopy:
    """Text for a helpful empty state."""

    title: str
    body: str
    action: str


def empty_state_for(kind: EmptyStateKind) -> EmptyStateCopy:
    """Return empty-state copy for a workflow step."""
    states = {
        "portfolio_setup": EmptyStateCopy(
            title="Start with a portfolio setup",
            body=(
                "Choose example assets, assign weights, and save the setup before "
                "running a historical simulation."
            ),
            action="Open Portfolio Setup",
        ),
        "historical_simulation": EmptyStateCopy(
            title="Run a historical simulation first",
            body=(
                "The risk and strategy pages use the latest simulation results "
                "and cleaned prices from the current session."
            ),
            action="Run Historical Simulation",
        ),
        "risk_dashboard": EmptyStateCopy(
            title="Risk views need a completed simulation",
            body=(
                "After a simulation, this dashboard can summarize drawdowns, "
                "rolling risk, stress scenarios, and exposure."
            ),
            action="Run Historical Simulation",
        ),
        "strategy_lab": EmptyStateCopy(
            title="Strategy comparisons need current price data",
            body=(
                "Run a historical simulation to load cleaned prices and save the "
                "portfolio settings used by the Strategy Lab."
            ),
            action="Run Historical Simulation",
        ),
    }
    return states[kind]
