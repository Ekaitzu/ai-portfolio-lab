# AI Portfolio Lab

AI Portfolio Lab is an educational Python and Streamlit project for portfolio
analysis experiments.

Version 0.7 redesigns the Streamlit product experience over the existing data,
backtesting, risk, and strategy layers. It does not change financial
calculations, add optimization, machine learning, recommendations, broker
integration, FastAPI, Docker, or trading automation.

## Setup

```bash
uv sync
```

## Quality Gate

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest
```

## Run The Streamlit App

```bash
uv run streamlit run app/streamlit_app.py
```

## Project Layout

- `app/` contains Streamlit entrypoints.
- `src/ai_portfolio_lab/` contains typed package code.
- `src/ai_portfolio_lab/backtesting/` contains the deterministic backtesting
  engine, transaction-cost model, and portfolio metrics.
- `src/ai_portfolio_lab/data/` contains data loading, cleaning, return, and
  cache helpers.
- `src/ai_portfolio_lab/domain/` contains shared portfolio domain objects.
- `src/ai_portfolio_lab/risk/` contains drawdown, worst-period, rolling,
  stress-test, exposure, and concentration helpers.
- `src/ai_portfolio_lab/strategies/` contains no-lookahead educational strategy
  schedule generators and comparison helpers.
- `src/ai_portfolio_lab/ui/` contains Streamlit input, theme, component, copy,
  table, and presentation helpers.
- `tests/` contains automated tests.
- `docs/` contains concise project documentation.

## Data Engine Note

The v0.2 data layer aligns assets on the union of observed dates and forward
fills missing prices. This is simple and deterministic, but mixed ETF and crypto
calendars need care because ETF prices can be forward-filled over crypto
weekends and holidays.

## Backtesting Note

The v0.3 backtester uses a simplified close-price execution model with
fractional shares. External contributions and withdrawals are excluded from
time-weighted returns; transaction costs remain included as performance drag.

## Streamlit MVP Note

The v0.4 app can fall back to deterministic artificial demo prices if live data
loading fails. Demo data is visibly labeled in the app and is not real market
history.

## Risk Dashboard Note

The v0.5 risk views use time-weighted returns for drawdowns and period analysis
so external cash flows do not distort risk charts. Stress scenarios and exposure
metadata are simple, deterministic, and educational.

## Strategy Lab Note

The v0.6 Strategy Lab compares simple educational strategies by generating
target-weight schedules that use only prior observed data. These are not
predictions, recommendations, or trading instructions.

## Product Redesign Note

The v0.7 Streamlit redesign improves navigation, layout, metric cards, banners,
empty states, and methodology copy. It is a UI/UX release only and preserves the
existing calculation behavior.
