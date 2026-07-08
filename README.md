# AI Portfolio Lab

AI Portfolio Lab is an educational portfolio laboratory for historical
simulation, risk review, and strategy comparison.

Version 1.8 adds reporting-currency conversion and optional fixed-inflation
real purchasing-power outputs around the audited financial engine. Native
provider-adjusted prices remain unchanged; analytics receive one
reporting-currency price frame. It does not add machine learning, provide
recommendations, connect to brokers, or automate trading.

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
- `/portfolio-builder` for the Guided Builder;
- `/instruments` for the real-instrument catalog;
- `/risk` for Understand Risk;
- `/strategies` for Compare Approaches;
- `/methodology` for Learn.

Portfolio settings are shared across these pages in local browser storage under
the versioned key `ai-portfolio-lab:portfolio-config`.

`auto` real-data mode is the default. Production analytics require validated
real market observations from the configured third-party provider or a verified
local cache. Demo, synthetic, proxy, similar-asset, or fabricated histories are
not accepted by production API request schemas.

Build & Simulate includes a deliberate data-readiness check before analytics
run. The API exposes both the requested calendar range and the effective market
observation range. Weekend and holiday boundaries may normalize to the first or
last real observation inside the requested range; genuine missing history still
fails with a typed coverage error.

## Market Data Cache

The application market-data cache defaults to `data/cache`. To move it to
another drive on Windows:

```powershell
setx AI_PORTFOLIO_LAB_CACHE_DIR "D:\AI-Portfolio-Lab-Cache"
```

This setting only controls AI Portfolio Lab market-data files. It is separate
from `UV_CACHE_DIR`, npm cache, and other tool caches.

Auto/live mode reuses historical closed-range cache entries and refreshes recent
cache entries after 24 hours. `cache_only` mode uses valid matching cache
entries regardless of age and never contacts the provider.

Cache sidecars must prove exact instrument/listing identity, provider,
currency, price-series semantics, adjustment basis, actual date coverage,
observation counts, and validation policy. Older cache entries without that
provenance are invalidated or bypassed and must be regenerated from the provider.
Version 1.8 also requires price-policy metadata including selected provider
field, policy version, distribution/split adjustment flags, and series kind.
FX cache entries use separate raw-close FX policy metadata, provider-pair
orientation, and currency-policy version.

## Guided Builder

The Guided Builder asks about goals, horizon, liquidity, emergency reserve,
income stability, loss capacity, loss reaction, experience, contribution pattern,
product preference, optional exclusions, and crypto preference. It assesses risk
capacity, risk tolerance, liquidity need, and experience separately, then applies
named hard constraints before showing an illustrative allocation model.

The builder is educational only. It is not personal financial advice, not a
regulated suitability assessment, and not an optimizer. It updates the saved web
portfolio only after explicit confirmation, preserves dates/capital/contribution
settings, and still requires the normal data-readiness check before simulation.

## Instrument Catalog

The primary web app can browse real instruments with stable instrument IDs,
ISINs, exposure labels, preferred listings, and historical-series status.
Instrument-mode analytics resolve provider symbols internally and return stable
instrument IDs in portfolio-facing labels. Reference-only and proxy catalog
entries are informational only and cannot be selected for simulations,
benchmarks, or defensive strategy sleeves.

Catalog metadata is educational and approximate. Search at your broker using
the ISIN; availability, minimum investment, and fees vary by broker and country.
See `docs/instrument_catalog_sources.md` for verification layers and limits.

## Financial Engine Contract

See `docs/financial_engine_audit.md` for the Version 1.7 audit findings and
`docs/financial_engine_spec.md` for formulas, accounting order, price-basis
policy, reporting-currency conversion, inflation outputs, and drawdown recovery
definitions.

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
removed during the web migration.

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
