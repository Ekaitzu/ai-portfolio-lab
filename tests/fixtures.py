"""Test-only deterministic market-data fixtures."""

from collections.abc import Sequence

import pandas as pd


def make_test_price_frame(
    symbols: Sequence[str],
    start: object,
    end: object,
) -> pd.DataFrame:
    """Create a deterministic real-shaped price frame for offline tests."""
    if not symbols:
        raise ValueError("At least one symbol is required.")

    dates = pd.bdate_range(start=start, end=end, name="date")
    if dates.empty:
        raise ValueError("Date range must contain at least one business day.")

    data: dict[str, list[float]] = {}
    for index, symbol in enumerate(symbols):
        base = 100.0 + index * 25.0
        data[symbol] = [base * (1.0 + day * 0.002) for day in range(len(dates))]

    return pd.DataFrame(data, index=dates, dtype=float)
