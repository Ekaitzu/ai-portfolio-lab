"""UI helper functions for the Streamlit application."""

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
    format_metric_value,
    metrics_to_display_frame,
)

__all__ = [
    "annual_returns_to_display_frame",
    "build_backtest_config",
    "build_drawdown_series",
    "format_metric_value",
    "make_demo_price_frame",
    "metrics_to_display_frame",
    "normalize_percentage_inputs",
    "validate_date_range",
    "validate_weight_inputs",
]
