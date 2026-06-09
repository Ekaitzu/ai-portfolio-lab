"""Worst-period analysis from time-weighted portfolio returns."""

import numpy as np
import pandas as pd


def calculate_monthly_returns(returns: pd.Series) -> pd.Series:
    """Compound daily time-weighted returns by calendar month."""
    clean_returns = _validate_returns(returns)
    monthly = (1.0 + clean_returns).resample("ME").prod() - 1.0
    monthly.name = "monthly_return"
    return monthly.astype(float)


def calculate_annual_returns(returns: pd.Series) -> pd.Series:
    """Compound daily time-weighted returns by calendar year."""
    clean_returns = _validate_returns(returns)
    date_index = pd.DatetimeIndex(clean_returns.index)
    annual = (1.0 + clean_returns).groupby(date_index.year).prod() - 1.0
    annual.index.name = "year"
    annual.name = "annual_return"
    return annual.astype(float)


def get_worst_months(returns: pd.Series, n: int = 5) -> pd.DataFrame:
    """Return the worst n calendar months sorted from lowest return upward."""
    if n <= 0:
        raise ValueError("n must be positive.")
    monthly = calculate_monthly_returns(returns).sort_values().head(n)
    monthly_index = pd.DatetimeIndex(monthly.index)
    return pd.DataFrame(
        {
            "period": monthly_index.strftime("%Y-%m"),
            "return": monthly.to_numpy(dtype=float),
        }
    )


def get_worst_years(returns: pd.Series, n: int = 5) -> pd.DataFrame:
    """Return the worst n calendar years sorted from lowest return upward."""
    if n <= 0:
        raise ValueError("n must be positive.")
    annual = calculate_annual_returns(returns).sort_values().head(n)
    return pd.DataFrame(
        {
            "period": [str(year) for year in annual.index],
            "return": annual.to_numpy(dtype=float),
        }
    )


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
