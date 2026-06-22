from ai_portfolio_lab.ui.copy import (
    EDUCATIONAL_DISCLAIMER,
    NO_RECOMMENDATIONS_NOTE,
    REAL_DATA_ONLY_NOTE,
    SIMPLIFIED_EXECUTION_NOTE,
    empty_state_for,
)


def test_shared_copy_contains_required_educational_language() -> None:
    assert "not financial advice" in EDUCATIONAL_DISCLAIMER.lower()
    assert "recommendations" in EDUCATIONAL_DISCLAIMER.lower()
    assert "validated real market observations" in REAL_DATA_ONLY_NOTE.lower()
    assert "verified local cache" in REAL_DATA_ONLY_NOTE.lower()
    assert "simplified close-price execution" in SIMPLIFIED_EXECUTION_NOTE.lower()
    assert "not to choose investments" in NO_RECOMMENDATIONS_NOTE.lower()


def test_empty_state_for_missing_setup_guides_next_action() -> None:
    empty_state = empty_state_for("historical_simulation")

    assert empty_state.title == "Run a historical simulation first"
    assert "latest simulation results" in empty_state.body
    assert empty_state.action == "Run Historical Simulation"


def test_empty_state_for_workflow_pages_is_specific() -> None:
    risk = empty_state_for("risk_dashboard")
    strategy = empty_state_for("strategy_lab")

    assert "drawdowns" in risk.body
    assert "cleaned prices" in strategy.body
