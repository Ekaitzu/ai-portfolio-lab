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
- `domain/` contains shared portfolio domain objects and the instrument catalog.
- `domain/catalog.py` contains typed exposure, instrument, listing, and
  historical-series definitions. `domain/assets.py` projects legacy symbol
  compatibility metadata from that catalog.
- `ui/` contains Streamlit presentation helpers for the legacy UI.
- `frontend/lib/education/` contains typed static education content for the
  web app. It does not own financial calculations or API data.

Financial, risk, and strategy calculations stay in `src/ai_portfolio_lab/`.
FastAPI routes validate and serialize. Next.js components present data and call
the API. UI files should not duplicate calculation formulas.

Version 1.3 adds metadata-backed live historical data and saved-cache modes. A
shared backend data service loads cleaned prices and provenance for backtest,
risk, and strategy endpoints.

Version 1.4 adds instrument-mode request handling. Backend services validate
that requests use either legacy symbols or stable instrument IDs, resolve exact
historical series to provider symbols internally, load/cache provider data, then
rename analytical columns back to stable instrument IDs before calling existing
calculation engines.

Version 1.5 adds requested/effective market-date handling and a reusable
`/api/data/readiness` preflight. Backend services normalize legitimate
non-trading request boundaries to real observation dates, reject genuine
coverage gaps, and expose effective ranges without changing analytics formulas.

Version 1.6 adds `portfolio_builder/`, a deterministic educational rule engine
that consumes questionnaire answers and catalog metadata to produce an
illustrative allocation model. It does not call data loading, readiness,
backtesting, risk, or strategy code; the generated model is applied to shared
frontend portfolio state only after user confirmation.

Version 1.7 adds `engine_metadata.py` and formal financial-engine audit/spec
documents. Analytics responses expose financial-engine, formula-spec, and
price-policy versions through data-source provenance.

Version 1.8 adds `currency/` and `inflation/` layers. Backend services load
native provider-adjusted prices, validate catalog currencies, load verified FX
pairs, convert all required series into the reporting currency, and only then
call the existing backtest, risk, and strategy engines. Strategy signals use the
same reporting-currency prices. Inflation outputs are calculated separately and
do not alter nominal results.

The application market-data cache defaults to `data/cache` and can be moved with
`AI_PORTFOLIO_LAB_CACHE_DIR`. API responses expose data-source provenance but do
not expose local filesystem paths. Cache CSV files have sidecar metadata with
provider, interval, request range, actual range, symbols, instrument/listing
identity, currency, price-series semantics, price policy, selected price field,
adjustment flags, validation policy, and original retrieval time so live mode can
apply deterministic freshness checks. Older CSV or metadata entries without this
provenance are invalidated.

Production API request schemas accept `auto`, `live`, or `cache_only`. `auto` is
the default and never uses demo, synthetic, proxy, or similar-asset data.
Provider requests use bounded retries for transient failures only. Invalid exact
series, empty responses, malformed frames, cache metadata mismatches, and
coverage failures remain typed errors.
