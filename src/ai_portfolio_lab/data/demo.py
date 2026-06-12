"""Deterministic artificial price data for offline demos and tests."""

from collections.abc import Sequence
from datetime import date

import numpy as np
import pandas as pd


def make_demo_price_frame(
    symbols: Sequence[str],
    start: date | str | pd.Timestamp,
    end: date | str | pd.Timestamp,
) -> pd.DataFrame:
    """Create deterministic artificial prices shaped like cleaned v0.2 data."""
    normalized_symbols = tuple(symbol.strip() for symbol in symbols if symbol.strip())
    if not normalized_symbols:
        raise ValueError("At least one symbol is required for demo data.")

    dates = pd.bdate_range(start=start, end=end, name="date")
    if dates.empty:
        raise ValueError("Demo data date range must include at least one business day.")

    steps = np.arange(len(dates), dtype=float)
    columns: dict[str, np.ndarray] = {}
    for position, symbol in enumerate(normalized_symbols):
        base_price = 100.0 + position * 25.0
        trend = 1.0 + (0.0006 + position * 0.0001) * steps
        cycle = 1.0 + 0.025 * np.sin((steps + position) / 8.0)
        columns[symbol] = base_price * trend * cycle

    prices = pd.DataFrame(columns, index=dates, dtype=float)
    prices.index.name = "date"
    return prices
