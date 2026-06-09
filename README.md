# AI Portfolio Lab

AI Portfolio Lab is an educational Python and Streamlit project for portfolio
analysis experiments.

Version 0.4 adds the first usable Streamlit MVP over the existing data and
backtesting engines. It does not implement Strategy Lab, optimization, machine
learning, recommendations, broker integration, FastAPI, Docker, or trading
automation.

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

## Run The Placeholder App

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
- `src/ai_portfolio_lab/ui/` contains Streamlit input and presentation helpers.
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
