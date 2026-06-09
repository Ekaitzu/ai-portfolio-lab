# AI Portfolio Lab

AI Portfolio Lab is an educational Python and Streamlit project for portfolio
analysis experiments.

Version 0.2 adds a data engine for adjusted historical prices, validation,
calendar alignment, simple daily/monthly returns, and local CSV caching. It does
not implement portfolio backtesting, portfolio metrics, strategy logic,
optimization, machine learning, broker integration, FastAPI, Docker, or trading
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
- `src/ai_portfolio_lab/data/` contains data loading, cleaning, return, and
  cache helpers.
- `tests/` contains automated tests.
- `docs/` contains concise project documentation.

## Data Engine Note

The v0.2 data layer aligns assets on the union of observed dates and forward
fills missing prices. This is simple and deterministic, but mixed ETF and crypto
calendars need care because ETF prices can be forward-filled over crypto
weekends and holidays.
