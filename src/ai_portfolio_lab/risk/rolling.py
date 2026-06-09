"""Rolling risk metrics from returns and cleaned prices."""

import numpy as np
import pandas as pd


def calculate_rolling_volatility(
    returns: pd.Series,
    window: int = 63,
    annualization_periods: int = 252,
) -> pd.Series:
    """Calculate rolling annualized volatility from simple returns."""
    if window <= 1:
        raise ValueError("window must be greater than 1.")
    if annualization_periods <= 0:
        raise ValueError("annualization_periods must be positive.")

    clean_returns = _validate_returns(returns)
    volatility = clean_returns.rolling(window).std(ddof=1)
    volatility = volatility * float(np.sqrt(annualization_periods))
    volatility.name = "rolling_volatility"
    return volatility.astype(float)


def calculate_rolling_correlation(
    portfolio_returns: pd.Series,
    benchmark_returns: pd.Series,
    window: int = 63,
) -> pd.Series:
    """Calculate rolling correlation after aligning portfolio and benchmark returns."""
    if window <= 1:
        raise ValueError("window must be greater than 1.")

    portfolio = _validate_returns(portfolio_returns).rename("portfolio")
    benchmark = _validate_returns(benchmark_returns).rename("benchmark")
    aligned = pd.concat([portfolio, benchmark], axis=1, join="inner").dropna()
    correlation = aligned["portfolio"].rolling(window).corr(aligned["benchmark"])
    correlation.name = "rolling_correlation"
    return correlation.astype(float)


def calculate_asset_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Calculate simple asset returns from cleaned price data."""
    if prices.empty:
        raise ValueError("Prices cannot be empty.")
    if not isinstance(prices.index, pd.DatetimeIndex):
        raise ValueError("Prices index must be a DatetimeIndex.")
    if prices.index.has_duplicates:
        raise ValueError("Prices index cannot contain duplicate dates.")
    if not prices.index.is_monotonic_increasing:
        raise ValueError("Prices index must be sorted ascending.")

    numeric_prices = prices.astype(float)
    if numeric_prices.isna().any().any():
        raise ValueError("Prices cannot contain missing values.")
    if (numeric_prices <= 0).any().any():
        raise ValueError("Prices must be positive.")

    returns = numeric_prices.pct_change(fill_method=None).dropna(axis=0, how="any")
    returns.index.name = prices.index.name
    return returns.astype(float)


def _validate_returns(returns: pd.Series) -> pd.Series:
    if returns.empty:
        raise ValueError("Returns cannot be empty.")
    if not isinstance(returns.index, pd.DatetimeIndex):
        raise ValueError("Returns index must be a DatetimeIndex.")
    if returns.index.has_duplicates:
        raise ValueError("Returns index cannot contain duplicate dates.")
    if not returns.index.is_monotonic_increasing:
        raise ValueError("Returns index must be sorted ascending.")

    clean_returns = returns.astype(float)
    if clean_returns.isna().any():
        raise ValueError("Returns cannot contain missing values.")
    if not np.isfinite(clean_returns.to_numpy(dtype=float)).all():
        raise ValueError("Returns cannot contain non-finite values.")
    return clean_returns
