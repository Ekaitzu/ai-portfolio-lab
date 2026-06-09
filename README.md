# AI Portfolio Lab

AI Portfolio Lab is an educational Python and Streamlit project for portfolio
analysis experiments.

Version 0.1 is only the project skeleton. It does not implement financial
calculations, data downloading, backtesting, machine learning, broker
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

## Run The Placeholder App

```bash
uv run streamlit run app/streamlit_app.py
```

## Project Layout

- `app/` contains Streamlit entrypoints.
- `src/ai_portfolio_lab/` contains typed package code.
- `tests/` contains automated tests.
- `docs/` contains concise project documentation.
