"""Drawdown analysis from time-weighted portfolio returns."""

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class DrawdownPeriod:
    """Summary of a drawdown period."""

    start: pd.Timestamp
    trough: pd.Timestamp
    recovery: pd.Timestamp | None
    depth: float
    duration_days: int
    recovered: bool


def calculate_drawdown_series(returns: pd.Series) -> pd.Series:
    """Calculate drawdowns from time-weighted returns using an initial baseline."""
    clean_returns = _validate_returns(returns)
    cumulative = _cumulative_returns(clean_returns)
    extended_values = np.concatenate(([1.0], cumulative.to_numpy(dtype=float)))
    running_peak = np.maximum.accumulate(extended_values)
    drawdown_values = extended_values / running_peak - 1.0
    drawdown = pd.Series(
        drawdown_values[1:],
        index=clean_returns.index,
        name="drawdown",
        dtype=float,
    )
    return drawdown


def get_max_drawdown_period(returns: pd.Series) -> DrawdownPeriod:
    """Return the deepest drawdown period."""
    periods = _find_drawdown_periods(_validate_returns(returns))
    if not periods:
        first_date = pd.Timestamp(returns.index[0])
        return DrawdownPeriod(
            start=first_date,
            trough=first_date,
            recovery=first_date,
            depth=0.0,
            duration_days=0,
            recovered=True,
        )
    return min(periods, key=lambda period: period.depth)


def get_top_drawdown_periods(returns: pd.Series, top_n: int = 5) -> pd.DataFrame:
    """Return the deepest drawdown periods sorted by depth ascending."""
    if top_n <= 0:
        raise ValueError("top_n must be positive.")

    periods = sorted(
        _find_drawdown_periods(_validate_returns(returns)),
        key=lambda period: period.depth,
    )[:top_n]
    return pd.DataFrame(
        [
            {
                "start": period.start,
                "trough": period.trough,
                "recovery": period.recovery,
                "depth": period.depth,
                "duration_days": period.duration_days,
                "recovered": period.recovered,
            }
            for period in periods
        ],
        columns=[
            "start",
            "trough",
            "recovery",
            "depth",
            "duration_days",
            "recovered",
        ],
    )


def _find_drawdown_periods(returns: pd.Series) -> list[DrawdownPeriod]:
    cumulative = _cumulative_returns(returns)
    dates = list(pd.DatetimeIndex(returns.index))
    values = np.concatenate(([1.0], cumulative.to_numpy(dtype=float)))

    periods: list[DrawdownPeriod] = []
    peak_value = 1.0
    peak_index = 0
    in_drawdown = False
    trough_index = 0
    trough_depth = 0.0

    for index in range(1, len(values)):
        value = float(values[index])
        if value >= peak_value:
            if in_drawdown:
                periods.append(
                    _build_period(
                        dates=dates,
                        peak_index=peak_index,
                        trough_index=trough_index,
                        recovery_index=index,
                        depth=trough_depth,
                    )
                )
                in_drawdown = False
            peak_value = value
            peak_index = index
            continue

        depth = value / peak_value - 1.0
        if not in_drawdown:
            in_drawdown = True
            trough_index = index
            trough_depth = depth
        elif depth < trough_depth:
            trough_index = index
            trough_depth = depth

    if in_drawdown:
        periods.append(
            _build_period(
                dates=dates,
                peak_index=peak_index,
                trough_index=trough_index,
                recovery_index=None,
                depth=trough_depth,
            )
        )

    return periods


def _build_period(
    *,
    dates: list[pd.Timestamp],
    peak_index: int,
    trough_index: int,
    recovery_index: int | None,
    depth: float,
) -> DrawdownPeriod:
    start = dates[peak_index - 1] if peak_index > 0 else dates[0]
    trough = dates[trough_index - 1]
    recovery = dates[recovery_index - 1] if recovery_index is not None else None
    end = recovery if recovery is not None else trough
    return DrawdownPeriod(
        start=start,
        trough=trough,
        recovery=recovery,
        depth=float(depth),
        duration_days=int((end - start).days),
        recovered=recovery is not None,
    )


def _cumulative_returns(returns: pd.Series) -> pd.Series:
    cumulative = (1.0 + returns).cumprod()
    cumulative.name = "cumulative_return"
    return cumulative.astype(float)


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
