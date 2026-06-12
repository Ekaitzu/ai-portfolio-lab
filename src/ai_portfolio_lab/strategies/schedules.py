"""No-lookahead target-weight schedule generators for educational strategies."""

from collections.abc import Mapping

import numpy as np
import pandas as pd

from ai_portfolio_lab.backtesting import RebalanceFrequency
from ai_portfolio_lab.domain import PortfolioAllocation

_DEFAULT_ANNUALIZATION_PERIODS = 252
_WEIGHT_TOLERANCE = 1e-6


def generate_buy_and_hold_weights(
    prices: pd.DataFrame,
    base_weights: Mapping[str, float],
) -> pd.DataFrame:
    """Generate a first-date-only target-weight schedule."""
    clean_prices = _validate_prices(prices)
    weights = _normalize_base_weights(base_weights)
    _validate_assets_exist(clean_prices, tuple(weights))
    return _build_schedule(clean_prices, [pd.Timestamp(clean_prices.index[0])], weights)


def generate_periodic_rebalance_weights(
    prices: pd.DataFrame,
    base_weights: Mapping[str, float],
    frequency: RebalanceFrequency = "monthly",
) -> pd.DataFrame:
    """Generate a static schedule that rebalances to base weights periodically."""
    clean_prices = _validate_prices(prices)
    weights = _normalize_base_weights(base_weights)
    _validate_assets_exist(clean_prices, tuple(weights))
    dates = _scheduled_dates(pd.DatetimeIndex(clean_prices.index), frequency)
    return _build_schedule(clean_prices, dates, weights)


def generate_momentum_weights(
    prices: pd.DataFrame,
    base_weights: Mapping[str, float],
    *,
    lookback_periods: int = 252,
    top_n: int = 1,
    frequency: RebalanceFrequency = "monthly",
) -> pd.DataFrame:
    """Generate equal-weight top-N momentum schedules using only prior prices."""
    if lookback_periods <= 0:
        raise ValueError("lookback_periods must be positive.")
    if top_n <= 0:
        raise ValueError("top_n must be positive.")

    clean_prices = _validate_prices(prices)
    weights = _normalize_base_weights(base_weights)
    assets = tuple(weights)
    _validate_assets_exist(clean_prices, assets)

    rows: list[pd.Series] = []
    for date in _scheduled_dates(pd.DatetimeIndex(clean_prices.index), frequency):
        history = _history_before(clean_prices.loc[:, list(assets)], date)
        if len(history) <= lookback_periods:
            row = pd.Series(weights, dtype=float)
        else:
            trailing = history.iloc[-1] / history.iloc[-lookback_periods - 1] - 1.0
            selected = list(trailing.sort_values(ascending=False).head(top_n).index)
            row = pd.Series(0.0, index=list(assets), dtype=float)
            row.loc[selected] = 1.0 / len(selected)
        row.name = date
        rows.append(row)
    return _schedule_from_rows(rows)


def generate_trend_following_weights(
    prices: pd.DataFrame,
    base_weights: Mapping[str, float],
    *,
    trend_window: int = 200,
    cash_like_asset: str | None = None,
    frequency: RebalanceFrequency = "monthly",
) -> pd.DataFrame:
    """Generate trend-following weights using prior close and prior average."""
    if trend_window <= 1:
        raise ValueError("trend_window must be greater than 1.")

    clean_prices = _validate_prices(prices)
    weights = _weights_with_cash_like(base_weights, clean_prices, cash_like_asset)
    cash_asset = _resolve_cash_like_asset(clean_prices, cash_like_asset)
    risky_assets = tuple(asset for asset in weights if asset != cash_asset)
    _validate_assets_exist(clean_prices, tuple(weights))

    rows: list[pd.Series] = []
    for date in _scheduled_dates(pd.DatetimeIndex(clean_prices.index), frequency):
        history = _history_before(clean_prices.loc[:, list(risky_assets)], date)
        if len(history) < trend_window:
            row = pd.Series(weights, dtype=float)
        else:
            prior_close = history.iloc[-1]
            prior_average = history.tail(trend_window).mean()
            row = pd.Series(0.0, index=list(weights), dtype=float)
            for asset in risky_assets:
                if float(prior_close[asset]) > float(prior_average[asset]):
                    row.loc[asset] = weights[asset]
                else:
                    row.loc[cash_asset] += weights[asset]
            row.loc[cash_asset] += weights[cash_asset]
        row.name = date
        rows.append(row)
    return _schedule_from_rows(rows)


def generate_volatility_target_weights(
    prices: pd.DataFrame,
    base_weights: Mapping[str, float],
    *,
    volatility_window: int = 63,
    target_volatility: float = 0.10,
    cash_like_asset: str | None = None,
    frequency: RebalanceFrequency = "monthly",
    annualization_periods: int = _DEFAULT_ANNUALIZATION_PERIODS,
) -> pd.DataFrame:
    """Generate long-only volatility-target schedules using prior returns."""
    if volatility_window <= 1:
        raise ValueError("volatility_window must be greater than 1.")
    if target_volatility <= 0:
        raise ValueError("target_volatility must be positive.")
    if annualization_periods <= 0:
        raise ValueError("annualization_periods must be positive.")

    clean_prices = _validate_prices(prices)
    weights = _weights_with_cash_like(base_weights, clean_prices, cash_like_asset)
    cash_asset = _resolve_cash_like_asset(clean_prices, cash_like_asset)
    risky_assets = tuple(asset for asset in weights if asset != cash_asset)
    _validate_assets_exist(clean_prices, tuple(weights))

    rows: list[pd.Series] = []
    for date in _scheduled_dates(pd.DatetimeIndex(clean_prices.index), frequency):
        history = _history_before(clean_prices.loc[:, list(risky_assets)], date)
        returns = history.pct_change(fill_method=None).dropna(axis=0, how="any")
        if len(returns) < volatility_window:
            row = pd.Series(weights, dtype=float)
        else:
            recent_returns = returns.tail(volatility_window)
            risky_weights = pd.Series(
                {asset: weights[asset] for asset in risky_assets},
                dtype=float,
            )
            portfolio_returns = recent_returns.dot(risky_weights)
            realized_volatility = float(portfolio_returns.std(ddof=1)) * float(
                np.sqrt(annualization_periods)
            )
            exposure = (
                1.0
                if realized_volatility <= 0 or not np.isfinite(realized_volatility)
                else min(1.0, target_volatility / realized_volatility)
            )
            row = pd.Series(0.0, index=list(weights), dtype=float)
            risky_total = float(risky_weights.sum())
            for asset in risky_assets:
                row.loc[asset] = weights[asset] * exposure
            row.loc[cash_asset] = weights[cash_asset] + risky_total * (1.0 - exposure)
        row.name = date
        rows.append(row)
    return _schedule_from_rows(rows)


def generate_inverse_volatility_weights(
    prices: pd.DataFrame,
    base_weights: Mapping[str, float],
    *,
    volatility_window: int = 63,
    frequency: RebalanceFrequency = "monthly",
) -> pd.DataFrame:
    """Generate simple inverse-volatility weights using prior returns only."""
    if volatility_window <= 1:
        raise ValueError("volatility_window must be greater than 1.")

    clean_prices = _validate_prices(prices)
    weights = _normalize_base_weights(base_weights)
    assets = tuple(weights)
    _validate_assets_exist(clean_prices, assets)

    rows: list[pd.Series] = []
    for date in _scheduled_dates(pd.DatetimeIndex(clean_prices.index), frequency):
        history = _history_before(clean_prices.loc[:, list(assets)], date)
        returns = history.pct_change(fill_method=None).dropna(axis=0, how="any")
        if len(returns) < volatility_window:
            row = pd.Series(weights, dtype=float)
        else:
            volatility = returns.tail(volatility_window).std(ddof=1)
            if (
                volatility.isna().any()
                or (volatility <= 0).any()
                or not np.isfinite(volatility.to_numpy(dtype=float)).all()
            ):
                row = pd.Series(weights, dtype=float)
            else:
                inverse_volatility = 1.0 / volatility
                row = (inverse_volatility / inverse_volatility.sum()).astype(float)
        row.name = date
        rows.append(row)
    return _schedule_from_rows(rows)


def _validate_prices(prices: pd.DataFrame) -> pd.DataFrame:
    if prices.empty:
        raise ValueError("Prices cannot be empty.")
    if not isinstance(prices.index, pd.DatetimeIndex):
        raise ValueError("Prices index must be a DatetimeIndex.")
    if prices.index.has_duplicates:
        raise ValueError("Prices cannot contain duplicate dates.")
    if not prices.index.is_monotonic_increasing:
        raise ValueError("Prices must be sorted ascending.")
    numeric_prices = prices.astype(float)
    if numeric_prices.isna().any().any():
        raise ValueError("Prices cannot contain missing values.")
    if (numeric_prices <= 0).any().any():
        raise ValueError("Prices must be positive.")
    numeric_prices.index.name = "date"
    return numeric_prices


def _normalize_base_weights(weights: Mapping[str, float]) -> dict[str, float]:
    allocation = PortfolioAllocation(weights)
    return dict(allocation.weights)


def _weights_with_cash_like(
    base_weights: Mapping[str, float],
    prices: pd.DataFrame,
    cash_like_asset: str | None,
) -> dict[str, float]:
    weights = _normalize_base_weights(base_weights)
    cash_asset = _resolve_cash_like_asset(prices, cash_like_asset)
    weights.setdefault(cash_asset, 0.0)
    return weights


def _resolve_cash_like_asset(prices: pd.DataFrame, cash_like_asset: str | None) -> str:
    if cash_like_asset is not None:
        asset = cash_like_asset.strip()
        if not asset:
            raise ValueError("cash_like_asset cannot be blank.")
        if asset not in prices.columns:
            raise ValueError("Cash-like asset must exist in price data.")
        return asset
    if "SHY" in prices.columns:
        return "SHY"
    raise ValueError("A cash-like asset such as SHY is required for this strategy.")


def _validate_assets_exist(prices: pd.DataFrame, assets: tuple[str, ...]) -> None:
    missing = [asset for asset in assets if asset not in prices.columns]
    if missing:
        raise ValueError(f"Missing assets in price data: {', '.join(missing)}.")


def _scheduled_dates(
    dates: pd.DatetimeIndex,
    frequency: RebalanceFrequency,
) -> list[pd.Timestamp]:
    if frequency == "none":
        return [pd.Timestamp(dates[0])]
    if frequency not in {"monthly", "quarterly", "yearly"}:
        raise ValueError("Unsupported rebalance frequency.")

    period_code = {"monthly": "M", "quarterly": "Q", "yearly": "Y"}[frequency]
    scheduled = [pd.Timestamp(dates[0])]
    initial_period = pd.Timestamp(dates[0]).to_period(period_code)
    seen_periods = {initial_period}
    for raw_date in dates[1:]:
        date = pd.Timestamp(raw_date)
        period = date.to_period(period_code)
        if period not in seen_periods:
            scheduled.append(date)
            seen_periods.add(period)
    return scheduled


def _history_before(prices: pd.DataFrame, date: pd.Timestamp) -> pd.DataFrame:
    return prices.loc[prices.index < date]


def _build_schedule(
    prices: pd.DataFrame,
    dates: list[pd.Timestamp],
    weights: Mapping[str, float],
) -> pd.DataFrame:
    rows = []
    for date in dates:
        row = pd.Series(weights, dtype=float)
        row.name = date
        rows.append(row)
    return _schedule_from_rows(rows).loc[:, list(weights)]


def _schedule_from_rows(rows: list[pd.Series]) -> pd.DataFrame:
    if not rows:
        raise ValueError("Weight schedule cannot be empty.")
    schedule = pd.DataFrame(rows)
    schedule.index = pd.DatetimeIndex(schedule.index)
    schedule.index.name = "date"
    schedule = schedule.fillna(0.0).astype(float)
    if (schedule.to_numpy(dtype=float) < -_WEIGHT_TOLERANCE).any():
        raise ValueError("Strategy weights must be non-negative.")
    row_sums = schedule.sum(axis=1)
    if not np.allclose(row_sums.to_numpy(dtype=float), 1.0, atol=_WEIGHT_TOLERANCE):
        raise ValueError("Strategy weight rows must sum to 1.0.")
    return schedule.clip(lower=0.0).astype(float)
