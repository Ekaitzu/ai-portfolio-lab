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

## Version 0.5

- Add a thin Streamlit Risk Dashboard over the latest backtest result.
- Add tested risk helpers for drawdowns, worst periods, rolling metrics, stress
  scenarios, exposure, and concentration.
- Keep risk calculations in package modules rather than Streamlit pages.

## Version 0.6

- Add a thin Streamlit Strategy Lab over existing cleaned prices and settings.
- Add tested no-lookahead schedule generators for simple educational strategies.
- Reuse the backtesting engine for transaction costs, cash flows, metrics, and
  risk views.

## Version 0.7

- Redesign the Streamlit navigation, page structure, cards, banners, tables, and
  methodology copy.
- Add reusable UI theme, component, copy, and table helpers.
- Preserve existing data, backtesting, risk, strategy, and metric behavior.

## Later Versions

- Add sample data workflows.
- Explore ML only after the baseline analysis layer is mature.
