"""Fixed-assumption inflation adjustment for purchasing-power views."""

from dataclasses import dataclass
from typing import Literal

import pandas as pd

from ai_portfolio_lab.engine_metadata import INFLATION_POLICY_VERSION

InflationMode = Literal["none", "fixed_assumption"]
MAX_FIXED_ANNUAL_INFLATION_RATE = 0.50

__all__ = [
    "INFLATION_POLICY_VERSION",
    "InflationAdjustment",
    "InflationMode",
    "calculate_fixed_inflation_adjustment",
    "validate_fixed_annual_inflation_rate",
]


@dataclass(frozen=True)
class InflationAdjustment:
    """Nominal and real wealth/index series under one inflation assumption."""

    inflation_mode: InflationMode
    fixed_annual_inflation_rate: float | None
    purchasing_power_reference_date: str
    inflation_index: pd.Series
    nominal_account_value: pd.Series
    real_account_value: pd.Series
    nominal_performance_wealth_index: pd.Series
    real_performance_wealth_index: pd.Series
    nominal_cagr: float
    real_cagr: float
    real_final_account_value: float


def validate_fixed_annual_inflation_rate(rate: float) -> float:
    """Validate the fixed annual inflation assumption."""
    rate = float(rate)
    if rate <= -1.0:
        raise ValueError("Fixed annual inflation rate must be greater than -100%.")
    if rate > MAX_FIXED_ANNUAL_INFLATION_RATE:
        raise ValueError("Fixed annual inflation rate must be no greater than 50%.")
    return rate


def calculate_fixed_inflation_adjustment(
    *,
    portfolio_values: pd.Series,
    returns: pd.Series,
    nominal_cagr: float,
    inflation_mode: InflationMode,
    fixed_annual_inflation_rate: float | None,
) -> InflationAdjustment:
    """Calculate nominal and real account/performance outputs."""
    values = _validate_series(portfolio_values, "portfolio_values")
    clean_returns = _validate_series(returns, "returns")
    if not values.index.equals(clean_returns.index):
        clean_returns = clean_returns.reindex(values.index)
        if clean_returns.isna().any():
            raise ValueError("Returns must align to portfolio value dates.")

    if inflation_mode == "none":
        annual_rate = 0.0
        fixed_rate = None
    else:
        if fixed_annual_inflation_rate is None:
            raise ValueError("A fixed annual inflation rate is required.")
        annual_rate = validate_fixed_annual_inflation_rate(fixed_annual_inflation_rate)
        fixed_rate = annual_rate

    inflation_index = _inflation_index(pd.DatetimeIndex(values.index), annual_rate)
    nominal_performance = (1.0 + clean_returns).cumprod()
    real_performance = nominal_performance / inflation_index
    real_account_value = values / inflation_index
    real_cagr = _calculate_cagr(real_performance)
    reference_date = pd.Timestamp(values.index[0]).strftime("%Y-%m-%d")
    return InflationAdjustment(
        inflation_mode=inflation_mode,
        fixed_annual_inflation_rate=fixed_rate,
        purchasing_power_reference_date=reference_date,
        inflation_index=inflation_index.rename("inflation_index"),
        nominal_account_value=values.rename("nominal_account_value"),
        real_account_value=real_account_value.rename("real_account_value"),
        nominal_performance_wealth_index=nominal_performance.rename(
            "nominal_performance_wealth_index"
        ),
        real_performance_wealth_index=real_performance.rename(
            "real_performance_wealth_index"
        ),
        nominal_cagr=float(nominal_cagr),
        real_cagr=float(real_cagr),
        real_final_account_value=float(real_account_value.iloc[-1]),
    )


def _inflation_index(index: pd.DatetimeIndex, annual_rate: float) -> pd.Series:
    reference = pd.Timestamp(index[0])
    day_counts = [(pd.Timestamp(date) - reference).days for date in index]
    values = [(1.0 + annual_rate) ** (days / 365.25) for days in day_counts]
    series = pd.Series(values, index=index, dtype=float)
    series.iloc[0] = 1.0
    return series


def _calculate_cagr(cumulative: pd.Series) -> float:
    if len(cumulative) < 2:
        return 0.0
    start_date = pd.Timestamp(cumulative.index[0])
    end_date = pd.Timestamp(cumulative.index[-1])
    elapsed_years = (end_date - start_date).days / 365.25
    if elapsed_years <= 0:
        return 0.0
    final_growth = float(cumulative.iloc[-1])
    if final_growth <= 0:
        return -1.0
    return float(final_growth ** (1.0 / elapsed_years) - 1.0)


def _validate_series(series: pd.Series, name: str) -> pd.Series:
    clean = series.astype(float).copy()
    if clean.empty:
        raise ValueError(f"{name} cannot be empty.")
    if not isinstance(clean.index, pd.DatetimeIndex):
        raise ValueError(f"{name} must use a DatetimeIndex.")
    if clean.index.has_duplicates or not clean.index.is_monotonic_increasing:
        raise ValueError(f"{name} index must be unique and sorted.")
    if clean.isna().any():
        raise ValueError(f"{name} cannot contain missing values.")
    return clean
