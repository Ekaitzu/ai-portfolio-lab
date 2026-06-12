# Roadmap

## Completed

- **0.1 Project Skeleton:** Python package, uv, pytest, Ruff, mypy, CI, and
  initial Streamlit placeholder.
- **0.2 Data Engine:** adjusted prices, validation, cleaning, alignment,
  returns, and CSV cache.
- **0.3 Backtesting Engine:** deterministic fractional-share simulations,
  transaction costs, time-weighted returns, and required portfolio metrics.
- **0.4 Streamlit MVP:** first data/backtesting UI with demo-data fallback.
- **0.5 Risk Dashboard:** package-level risk helpers and Streamlit risk page.
- **0.6 Strategy Lab:** no-lookahead educational strategy schedules and
  comparison.
- **0.7 Streamlit Redesign:** improved legacy Streamlit layout and copy.
- **0.8 Web Foundation:** FastAPI backend, Next.js frontend, and `/api/backtest`.
- **0.9 Web Risk And Strategy:** `/api/risk`, `/api/strategies/compare`, and
  working web pages.
- **1.0 Web Product Polish:** web-primary UX polish, docs cleanup, and
  Streamlit legacy/deprecation documentation.

## Later Candidates

- Sample-data workflows and richer local demos.
- OpenAPI-generated frontend types.
- More production-oriented deployment planning.
- ML research only after the baseline analysis layer remains stable and well
  documented.

Any future financial feature must include explicit assumptions, no-lookahead
tests where relevant, and clear educational wording.
