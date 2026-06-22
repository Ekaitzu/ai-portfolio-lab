"""Validation and cleaning helpers for market price time series."""

from typing import Literal, cast

import numpy as np
import pandas as pd
from pandas.api.types import is_numeric_dtype


class DataValidationError(ValueError):
    """Raised when market data does not match the expected price-frame shape."""


def validate_price_frame(prices: pd.DataFrame) -> None:
    """Validate the standard wide price-frame representation."""
    _validate_structure(prices)

    index = _as_datetime_index(prices.index)
    if index.has_duplicates:
        raise DataValidationError("Price data contains duplicate dates.")
    if not index.is_monotonic_increasing:
        raise DataValidationError("Price data index must be sorted ascending.")

    invalid_columns = [
        str(column) for column in prices.columns if not is_numeric_dtype(prices[column])
    ]
    if invalid_columns:
        raise DataValidationError(
            f"Price columns must contain numeric values: {', '.join(invalid_columns)}."
        )

    if prices.isna().all(axis=0).any():
        empty_columns = [str(column) for column in prices.columns[prices.isna().all()]]
        raise DataValidationError(
            f"Price columns cannot be entirely missing: {', '.join(empty_columns)}."
        )

    values = prices.to_numpy(dtype=float)
    if not np.isfinite(values[~np.isnan(values)]).all():
        raise DataValidationError("Price data contains non-finite values.")
    if (values[~np.isnan(values)] <= 0).any():
        raise DataValidationError("Price data contains non-positive prices.")


def clean_price_frame(prices: pd.DataFrame) -> pd.DataFrame:
    """Normalize a price frame while preserving the wide ticker-column shape."""
    cleaned = _normalize_price_frame(prices)
    validate_price_frame(cleaned)
    return cleaned


def align_price_frame(
    prices: pd.DataFrame,
    method: Literal["ffill"] = "ffill",
) -> pd.DataFrame:
    """Align assets on the union of observed dates using deterministic filling.

    Version 0.2 intentionally does not invent an exchange calendar. Forward-filled
    ETF prices over crypto weekends or holidays can affect later return,
    correlation, and volatility calculations.
    """
    if method != "ffill":
        raise ValueError("Version 0.2 only supports forward-fill alignment.")

    normalized = _normalize_price_frame(prices)
    index = _as_datetime_index(normalized.index)
    if index.has_duplicates:
        raise DataValidationError("Price data contains duplicate dates.")

    observed = normalized.sort_index()
    last_observations = {
        column: observed[column].dropna().index.max() for column in observed.columns
    }
    aligned = observed
    union_index = pd.DatetimeIndex(aligned.index.unique()).sort_values()
    union_index.name = "date"
    aligned = aligned.reindex(union_index).ffill()
    for column, last_observation in last_observations.items():
        if pd.isna(last_observation):
            continue
        aligned.loc[aligned.index > last_observation, column] = np.nan
    aligned = aligned.dropna(axis=0, how="any")
    aligned.index.name = "date"
    aligned = aligned.astype(float)

    validate_price_frame(aligned)
    return aligned


def _normalize_price_frame(prices: pd.DataFrame) -> pd.DataFrame:
    _validate_structure(prices)

    index = _as_datetime_index(prices.index)
    if index.tz is not None:
        index = index.tz_localize(None)
    index = pd.DatetimeIndex(index)
    index.name = "date"

    column_names = [str(column).strip() for column in prices.columns]
    if len(set(column_names)) != len(column_names):
        raise DataValidationError("Price data contains duplicate columns.")

    try:
        normalized = prices.copy()
        normalized.columns = column_names
        normalized.index = index
        normalized = normalized.apply(pd.to_numeric, errors="raise")
        normalized = normalized.astype(float)
    except (TypeError, ValueError) as exc:
        raise DataValidationError("Price data contains nonnumeric values.") from exc

    return cast(pd.DataFrame, normalized)


def _validate_structure(prices: pd.DataFrame) -> None:
    if prices.empty:
        raise DataValidationError("Price data cannot be empty.")
    if not isinstance(prices.index, pd.DatetimeIndex):
        raise DataValidationError("Price data index must be a DatetimeIndex.")
    if len(prices.columns) == 0:
        raise DataValidationError("Price data must contain at least one column.")
    if any(str(column).strip() == "" for column in prices.columns):
        raise DataValidationError("Price data contains an empty column name.")


def _as_datetime_index(index: pd.Index) -> pd.DatetimeIndex:
    if not isinstance(index, pd.DatetimeIndex):
        raise DataValidationError("Price data index must be a DatetimeIndex.")
    return index
