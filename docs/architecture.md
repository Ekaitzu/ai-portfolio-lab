# Architecture

AI Portfolio Lab is a modular monolith with a web-primary product surface.

## Runtime Shape

```text
Next.js frontend -> FastAPI backend -> ai_portfolio_lab package
```

- `frontend/` contains the primary TypeScript web UI.
- `backend/api/` contains FastAPI routes, Pydantic schemas, shared request
  services, and pandas JSON serializers.
- `src/ai_portfolio_lab/` contains tested Python package logic.
- `app/` contains the legacy Streamlit UI.

## Package Boundaries

- `data/` loads, cleans, validates, aligns, and caches price data.
- `backtesting/` runs deterministic fractional-share simulations and metrics.
- `risk/` provides drawdown, rolling, stress, exposure, and period analysis.
- `strategies/` generates no-lookahead educational weight schedules.
- `domain/` contains shared portfolio domain objects.
- `domain/assets.py` contains the Python source of truth for educational asset
  metadata used by APIs and web labels.
- `ui/` contains Streamlit presentation helpers for the legacy UI.
- `frontend/lib/education/` contains typed static education content for the
  web app. It does not own financial calculations or API data.

Financial, risk, and strategy calculations stay in `src/ai_portfolio_lab/`.
FastAPI routes validate and serialize. Next.js components present data and call
the API. UI files should not duplicate calculation formulas.

Version 1.3 adds explicit demo, live historical, and saved-cache data modes. A
shared backend data service loads cleaned prices and provenance for backtest,
risk, and strategy endpoints. Demo data remains the default web flow.

The application market-data cache defaults to `data/cache` and can be moved with
`AI_PORTFOLIO_LAB_CACHE_DIR`. API responses expose data-source provenance but do
not expose local filesystem paths. Cache CSV files have sidecar metadata with
provider, interval, request range, actual range, symbols, and original retrieval
time so live mode can apply deterministic freshness checks.
