"""Data loading, cleaning, caching, and return calculation helpers."""

from ai_portfolio_lab.data.cleaning import (
    DataValidationError,
    align_price_frame,
    clean_price_frame,
    validate_price_frame,
)
from ai_portfolio_lab.data.demo import make_demo_price_frame
from ai_portfolio_lab.data.loaders import (
    DEFAULT_ASSETS,
    download_price_history,
    load_price_history,
)
from ai_portfolio_lab.data.returns import (
    calculate_daily_returns,
    calculate_monthly_returns,
)

__all__ = [
    "DEFAULT_ASSETS",
    "DataValidationError",
    "align_price_frame",
    "calculate_daily_returns",
    "calculate_monthly_returns",
    "clean_price_frame",
    "download_price_history",
    "load_price_history",
    "make_demo_price_frame",
    "validate_price_frame",
]
