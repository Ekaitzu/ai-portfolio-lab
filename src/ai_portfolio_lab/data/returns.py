"""Simple return calculations for cleaned price frames."""

import pandas as pd

from ai_portfolio_lab.data.cleaning import clean_price_frame


def calculate_daily_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Calculate simple daily percentage returns from adjusted prices."""
    cleaned = clean_price_frame(prices)
    returns = cleaned.pct_change(fill_method=None).dropna(axis=0, how="any")
    returns.index.name = "date"
    return returns.astype(float)


def calculate_monthly_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Calculate simple monthly percentage returns from month-end prices."""
    cleaned = clean_price_frame(prices)
    monthly_prices = cleaned.resample("ME").last()
    returns = monthly_prices.pct_change(fill_method=None).dropna(axis=0, how="any")
    returns.index.name = "date"
    return returns.astype(float)
