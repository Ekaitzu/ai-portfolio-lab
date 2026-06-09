# Roadmap

## Version 0.1

- Create the Python project skeleton.
- Configure `uv`, Ruff, mypy, pytest, and CI.
- Add a minimal Streamlit placeholder.
- Document project scope and assumptions.

## Version 0.2

- Add adjusted historical price loading.
- Add price validation, cleaning, date alignment, simple returns, and CSV cache.
- Keep tests offline with artificial data and mocked loader responses.

## Version 0.3

- Add deterministic fractional-share buy-and-hold and rebalanced backtesting.
- Add transaction-cost logging and required portfolio metrics.
- Keep external cash flows out of time-weighted investment returns.

## Version 0.4

- Add a thin Streamlit MVP over the data and backtesting engines.
- Display portfolio value, time-weighted drawdown, metrics, annual returns,
  realized weights, and transaction logs.
- Clearly label artificial demo data when live data loading fails.

## Later Versions

- Add sample data workflows.
- Add risk and performance visualizations.
- Explore ML only after the baseline analysis layer is mature.
