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
- `ui/` contains Streamlit presentation helpers for the legacy UI.

Financial, risk, and strategy calculations stay in `src/ai_portfolio_lab/`.
FastAPI routes validate and serialize. Next.js components present data and call
the API. UI files should not duplicate calculation formulas.

Version 1.0 is product polish and migration cleanup only. It keeps endpoint
paths stable, keeps demo data as the default web flow, and does not add
authentication, databases, Docker, deployment, ML, broker integration,
recommendations, or trading automation.
