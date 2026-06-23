"""Portfolio-level metrics for simple-return backtests."""

from dataclasses import dataclass
from typing import cast

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class PortfolioMetrics:
    """Required v0.3 portfolio-level metrics."""

    cagr: float
    annualized_volatility: float
    max_drawdown: float
    sharpe_ratio: float
    sortino_ratio: float
    calmar_ratio: float
    annual_returns: pd.Series


def calculate_portfolio_metrics(
    returns: pd.Series,
    *,
    risk_free_rate: float = 0.0,
    annualization_periods: int = 252,
) -> PortfolioMetrics:
    """Calculate portfolio-level metrics from simple time-weighted returns."""
    clean_returns = _validate_returns(returns)
    cumulative = (1.0 + clean_returns).cumprod()

    cagr = _calculate_cagr(cumulative)
    annualized_volatility = _calculate_annualized_volatility(
        clean_returns,
        annualization_periods,
    )
    max_drawdown = _calculate_max_drawdown(cumulative)
    sharpe_ratio = _calculate_sharpe_ratio(
        clean_returns,
        risk_free_rate,
        annualization_periods,
        annualized_volatility,
    )
    sortino_ratio = _calculate_sortino_ratio(
        clean_returns,
        risk_free_rate,
        annualization_periods,
    )
    calmar_ratio = cagr / abs(max_drawdown) if max_drawdown < 0 else 0.0
    annual_returns = _calculate_annual_returns(clean_returns)

    return PortfolioMetrics(
        cagr=float(cagr),
        annualized_volatility=float(annualized_volatility),
        max_drawdown=float(max_drawdown),
        sharpe_ratio=float(sharpe_ratio),
        sortino_ratio=float(sortino_ratio),
        calmar_ratio=float(calmar_ratio),
        annual_returns=annual_returns,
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
    if not np.isfinite(clean_returns.to_numpy()).all():
        raise ValueError("Returns cannot contain non-finite values.")
    return clean_returns


def _calculate_cagr(cumulative: pd.Series) -> float:
    if len(cumulative) < 2:
        return 0.0

    start_date = cumulative.index[0]
    end_date = cumulative.index[-1]
    elapsed_years = (end_date - start_date).days / 365.25
    if elapsed_years <= 0:
        return 0.0

    final_growth = float(cumulative.iloc[-1])
    if final_growth <= 0:
        return -1.0
    return float(final_growth ** (1.0 / elapsed_years) - 1.0)


def _calculate_annualized_volatility(
    returns: pd.Series,
    annualization_periods: int,
) -> float:
    if annualization_periods <= 0:
        raise ValueError("Annualization periods must be positive.")
    if len(returns) < 2:
        return 0.0
    volatility = returns.std(ddof=1)
    if pd.isna(volatility):
        return 0.0
    return float(volatility) * float(np.sqrt(annualization_periods))


def _calculate_max_drawdown(cumulative: pd.Series) -> float:
    values = np.concatenate(([1.0], cumulative.to_numpy(dtype=float)))
    running_peak = np.maximum.accumulate(values)
    drawdown = values / running_peak - 1.0
    return float(np.min(drawdown))


def _calculate_sharpe_ratio(
    returns: pd.Series,
    risk_free_rate: float,
    annualization_periods: int,
    annualized_volatility: float,
) -> float:
    if annualized_volatility == 0.0:
        return 0.0
    periodic_risk_free_rate = _periodic_risk_free_rate(
        risk_free_rate,
        annualization_periods,
    )
    excess_returns = returns - periodic_risk_free_rate
    annualized_excess_return = float(excess_returns.mean()) * annualization_periods
    return annualized_excess_return / annualized_volatility


def _calculate_sortino_ratio(
    returns: pd.Series,
    risk_free_rate: float,
    annualization_periods: int,
) -> float:
    periodic_risk_free_rate = _periodic_risk_free_rate(
        risk_free_rate,
        annualization_periods,
    )
    excess_returns = returns - periodic_risk_free_rate
    downside_returns = excess_returns.clip(upper=0.0)
    downside_deviation = float(
        np.sqrt(np.mean(np.square(downside_returns.to_numpy())))
        * np.sqrt(annualization_periods)
    )
    if downside_deviation == 0.0:
        return 0.0
    annualized_excess_return = float(excess_returns.mean()) * annualization_periods
    return annualized_excess_return / downside_deviation


def _calculate_annual_returns(returns: pd.Series) -> pd.Series:
    index = cast(pd.DatetimeIndex, returns.index)
    annual_returns = (1.0 + returns).groupby(index.year).prod() - 1.0
    annual_returns.index.name = "year"
    annual_returns.name = "annual_return"
    return annual_returns.astype(float)


def _periodic_risk_free_rate(
    risk_free_rate: float,
    annualization_periods: int,
) -> float:
    if annualization_periods <= 0:
        raise ValueError("Annualization periods must be positive.")
    if risk_free_rate <= -1:
        raise ValueError("Risk-free rate must be greater than -1.0.")
    return float((1.0 + risk_free_rate) ** (1.0 / annualization_periods) - 1.0)
