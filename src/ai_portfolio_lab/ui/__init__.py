"""UI helper functions for the Streamlit application."""

from ai_portfolio_lab.ui.components import (
    MetricCard,
    format_card_value,
    metric_card,
    render_banner,
    render_empty_state,
    render_metric_cards,
    render_page_header,
    render_section_header,
    render_workflow_cards,
    settings_summary_frame,
    tone_for_signed_value,
    weight_summary_card,
)
from ai_portfolio_lab.ui.copy import (
    DEMO_DATA_WARNING,
    EDUCATIONAL_DISCLAIMER,
    NO_RECOMMENDATIONS_NOTE,
    SIMPLIFIED_EXECUTION_NOTE,
    empty_state_for,
)
from ai_portfolio_lab.ui.demo_data import make_demo_price_frame
from ai_portfolio_lab.ui.inputs import (
    build_backtest_config,
    normalize_percentage_inputs,
    validate_date_range,
    validate_weight_inputs,
)
from ai_portfolio_lab.ui.presentation import (
    annual_returns_to_display_frame,
    build_drawdown_series,
    build_strategy_drawdown_frame,
    build_strategy_value_frame,
    format_metric_value,
    metrics_to_display_frame,
    strategy_comparison_to_display_frame,
)
from ai_portfolio_lab.ui.tables import (
    format_concentration_frame,
    format_drawdown_periods_frame,
    format_exposure_frame,
    format_return_periods_frame,
    format_stress_results_frame,
    format_transactions_frame,
)
from ai_portfolio_lab.ui.theme import configure_page

__all__ = [
    "DEMO_DATA_WARNING",
    "EDUCATIONAL_DISCLAIMER",
    "MetricCard",
    "NO_RECOMMENDATIONS_NOTE",
    "SIMPLIFIED_EXECUTION_NOTE",
    "annual_returns_to_display_frame",
    "build_backtest_config",
    "build_drawdown_series",
    "build_strategy_drawdown_frame",
    "build_strategy_value_frame",
    "configure_page",
    "empty_state_for",
    "format_card_value",
    "format_concentration_frame",
    "format_drawdown_periods_frame",
    "format_exposure_frame",
    "format_metric_value",
    "format_return_periods_frame",
    "format_stress_results_frame",
    "format_transactions_frame",
    "make_demo_price_frame",
    "metric_card",
    "metrics_to_display_frame",
    "normalize_percentage_inputs",
    "render_banner",
    "render_empty_state",
    "render_metric_cards",
    "render_page_header",
    "render_section_header",
    "render_workflow_cards",
    "settings_summary_frame",
    "strategy_comparison_to_display_frame",
    "tone_for_signed_value",
    "validate_date_range",
    "validate_weight_inputs",
    "weight_summary_card",
]
