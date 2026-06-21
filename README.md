# AI Portfolio Lab

AI Portfolio Lab is an educational portfolio laboratory for historical
simulation, risk review, and strategy comparison.

Version 1.3 adds explicit demo, live historical, and saved-cache data modes with
data-source provenance. It does not change financial calculations, strategy
logic, risk formulas, add machine learning, provide recommendations, connect to
brokers, or automate trading.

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

- `/backtest` for Build & Simulate;
- `/risk` for Understand Risk;
- `/strategies` for Compare Approaches;
- `/methodology` for Learn.

Portfolio settings are shared across these pages in local browser storage under
the versioned key `ai-portfolio-lab:portfolio-config`.

Demo data is the default for deterministic offline flows. It is artificial and
not real market history. Live historical data uses the existing yfinance-backed
loader and the local application market-data cache.

## Market Data Cache

The application market-data cache defaults to `data/cache`. To move it to
another drive on Windows:

```powershell
setx AI_PORTFOLIO_LAB_CACHE_DIR "D:\AI-Portfolio-Lab-Cache"
```

This setting only controls AI Portfolio Lab market-data files. It is separate
from `UV_CACHE_DIR`, npm cache, and other tool caches.

Live mode reuses historical closed-range cache entries and refreshes recent
cache entries after 24 hours. Saved-cache mode uses valid matching cache entries
regardless of age and never contacts the provider.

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
removed in v1.3.

```bash
uv run streamlit run app/streamlit_app.py
```

See `docs/streamlit_deprecation.md` for status and migration notes.
Dependency warning review notes are tracked in `docs/dependency_warnings.md`.

## Project Layout

- `backend/` contains FastAPI routes, schemas, shared services, and serializers.
- `frontend/` contains the primary Next.js web app.
- `frontend/lib/education/` contains typed static education content for web
  explanations and Learn links.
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
