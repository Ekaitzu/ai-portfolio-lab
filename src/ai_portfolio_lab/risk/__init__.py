"""Risk analysis helpers for portfolio backtests."""

from ai_portfolio_lab.risk.drawdown import (
    DrawdownPeriod,
    calculate_drawdown_series,
    get_max_drawdown_period,
    get_top_drawdown_periods,
)
from ai_portfolio_lab.risk.exposure import (
    DEFAULT_ASSET_METADATA,
    AssetMetadata,
    aggregate_exposure,
    calculate_concentration,
)
from ai_portfolio_lab.risk.periods import (
    calculate_annual_returns,
    calculate_monthly_returns,
    get_worst_months,
    get_worst_years,
)
from ai_portfolio_lab.risk.rolling import (
    calculate_asset_returns,
    calculate_rolling_correlation,
    calculate_rolling_volatility,
)
from ai_portfolio_lab.risk.stress import (
    StressScenario,
    get_default_stress_scenarios,
    run_stress_tests,
)

__all__ = [
    "DEFAULT_ASSET_METADATA",
    "AssetMetadata",
    "DrawdownPeriod",
    "StressScenario",
    "aggregate_exposure",
    "calculate_annual_returns",
    "calculate_asset_returns",
    "calculate_concentration",
    "calculate_drawdown_series",
    "calculate_monthly_returns",
    "calculate_rolling_correlation",
    "calculate_rolling_volatility",
    "get_default_stress_scenarios",
    "get_max_drawdown_period",
    "get_top_drawdown_periods",
    "get_worst_months",
    "get_worst_years",
    "run_stress_tests",
]
