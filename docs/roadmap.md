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
- **1.1 Guided Portfolio Flow:** shared browser-local portfolio state, friendly
  asset labels, clearer workflow navigation, and basic/advanced controls.
- **1.2 Financial Education And Explainability:** typed frontend education
  catalog, contextual explanations, fixed diagrams, and richer Learn hub.
- **1.3 Live Data And Cache Integration:** live historical and saved-cache data
  modes with shared backend provenance metadata.
- **1.4 Real Asset Universe And Instrument Catalog:** typed real-instrument
  catalog, `/api/instruments`, `/instruments`, stable instrument-ID analytics,
  and legacy symbol compatibility.
- **1.5 Market Data Reliability And Coverage Intelligence:** requested versus
  effective market-date handling, data-readiness preflight, provider retry
  diagnostics, stricter cache/gap validation, and clearer provenance UI.
- **1.6 Educational Profile-Based Portfolio Builder:** guided questionnaire,
  separate capacity/tolerance/liquidity/experience assessment, deterministic
  hard constraints, and explicit review before applying an illustrative model.
- **1.7 Financial Engine Audit And Total-Return Integrity:** documented
  calculation contract, explicit provider-adjusted price policy, cache
  price-policy metadata, manual reference cases, and drawdown recovery
  durations.
- **1.8 Currency, Inflation And Real Returns:** reporting-currency conversion
  before analytics, FX raw-close policy and staleness controls, and separate
  fixed-inflation real account/performance outputs.
- **Current data policy:** production analytics are real-market-data-only. The
  default `auto` mode uses verified cache or provider observations and fails
  with typed errors when complete real data is unavailable.

## Later Candidates

- OpenAPI-generated frontend types.
- More production-oriented deployment planning.
- ML research only after the baseline analysis layer remains stable and well
  documented.

Any future financial feature must include explicit assumptions, no-lookahead
tests where relevant, and clear educational wording.
