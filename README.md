# AI Portfolio Lab

AI Portfolio Lab is an educational portfolio laboratory for historical
simulation, risk review, and strategy comparison.

Version 1.0 makes the FastAPI + Next.js web app the primary product experience.
It does not change financial calculations, add new strategies, add machine
learning, provide recommendations, connect to brokers, or automate trading.

## Primary Web App

Run the backend in one terminal:

```bash
uv run uvicorn backend.api.main:app --reload
```

Run the frontend in another terminal:

```bash
cd frontend
npm run dev
```

The primary UI is:

```text
frontend/ + backend/api/
```

The web app includes:

- `/backtest` for historical simulation;
- `/risk` for risk dashboard views;
- `/strategies` for educational strategy comparison;
- `/methodology` for assumptions, limitations, and migration status.

Demo data is the default for deterministic offline flows. It is artificial and
not real market history.

## Setup

```bash
uv sync
cd frontend
npm install
```

## Quality Gate

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src backend
uv run pytest
cd frontend
npm run lint
npm run typecheck
npm run build
```

## Legacy Streamlit UI

Streamlit remains available as a legacy UI during the web migration. It is not
removed in v1.0.

```bash
uv run streamlit run app/streamlit_app.py
```

See `docs/streamlit_deprecation.md` for status and migration notes.
Dependency warning review notes are tracked in `docs/dependency_warnings.md`.

## Project Layout

- `backend/` contains FastAPI routes, schemas, shared services, and serializers.
- `frontend/` contains the primary Next.js web app.
- `app/` contains the legacy Streamlit UI.
- `src/ai_portfolio_lab/` contains typed package code for data, backtesting,
  risk, strategy, domain, and Streamlit UI helpers.
- `tests/` contains automated Python tests.
- `docs/` contains concise product, architecture, financial, and roadmap notes.

## Product Boundaries

AI Portfolio Lab is not a trading bot, broker integration, or regulated
financial advisory product. Outputs are educational historical simulations and
scenario analyses, not investment advice, recommendations, or performance
promises.
