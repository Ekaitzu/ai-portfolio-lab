"""Inflation adjustment helpers for real purchasing-power outputs."""

from ai_portfolio_lab.inflation.fixed import (
    INFLATION_POLICY_VERSION,
    InflationAdjustment,
    InflationMode,
    calculate_fixed_inflation_adjustment,
    validate_fixed_annual_inflation_rate,
)

__all__ = [
    "INFLATION_POLICY_VERSION",
    "InflationAdjustment",
    "InflationMode",
    "calculate_fixed_inflation_adjustment",
    "validate_fixed_annual_inflation_rate",
]
