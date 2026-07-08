# Product Spec

AI Portfolio Lab is an educational web product for learning portfolio analysis
concepts through historical simulation, risk review, and simple strategy
comparison.

## Target User

Learners, builders, and researchers who want an inspectable portfolio laboratory
with clear assumptions and no recommendation language.

## Current Scope

- Configure example assets, target weights, dates, capital, cash flows,
  transaction costs, and benchmarks.
- Run historical simulations through the existing Python engine using validated
  real market observations.
- Review key metrics, portfolio value, annual returns, realized weights, and
  transactions.
- Review risk views: drawdown, worst periods, rolling risk, stress scenarios,
  exposure, and concentration.
- Compare simple educational strategy rules generated without lookahead.
- Use `auto` real-data mode by default: verified matching cache first, then the
  configured third-party provider, then a typed error if complete real data
  cannot be obtained.
- Use saved cache-only data when explicitly selected; it never contacts the
  provider and never fabricates data.
- Browse a real-instrument catalog with ISINs, listings, exposure labels, and
  historical-series availability.
- Run analytics by stable instrument IDs when exact history is available.
- Check historical-data readiness before simulation, including cache/provider
  status, requested range, effective market-observation range, and limiting
  instruments when data is unavailable.
- Complete a guided educational questionnaire that can produce an editable
  illustrative portfolio model from the real-instrument catalog.
- Read contextual explanations for displayed metrics, risk views, strategy
  rules, advanced settings, and glossary terms.
- Inspect financial-engine, formula-spec, and price-policy versions in result
  provenance.
- Select a reporting currency for analytics and optionally view fixed-inflation
  real purchasing-power outputs separately from nominal account values.

## Out Of Scope

No investment recommendations, ML, prediction models, broker integration,
automatic trading, authentication, databases, deployment, Docker, payments,
taxes, leverage, shorting, or advanced execution modeling.

## Version 1.3

Version 1.3 adds live historical provider data, metadata-backed local caching,
and deterministic cache freshness. API responses include provenance metadata
without changing numerical result meaning.

## Version 1.4

Version 1.4 adds a verified educational instrument catalog, `/api/instruments`,
the `/instruments` web page, and instrument-mode analytics. Proxy and
reference-only instruments are browsable only and cannot be silently simulated.

## Version 1.5

Version 1.5 is a data-reliability and transparency release. It adds
requested/effective market-date semantics, a readiness endpoint and review UI,
bounded transient-provider retries, stricter gap detection, and clearer cache
diagnostics. It does not introduce new financial analytics.

## Version 1.6

Version 1.6 adds the Guided Builder. It assesses capacity, tolerance, liquidity,
and experience separately, applies deterministic hard constraints, and generates
an educational model that must be reviewed and confirmed before it changes the
saved portfolio. The output is not advice, a suitability assessment, a forecast,
or an optimized allocation.

## Version 1.7

Version 1.7 documents the financial-engine contract. It makes the
provider-adjusted close policy explicit, rejects raw-close fallback, ties cache
reuse to price-policy metadata, exposes engine versions in analytics
provenance, and adds drawdown recovery and underwater duration fields. It does
not add new financial products, strategies, forecasts, or advice.

## Version 1.8

Version 1.8 adds reporting-currency conversion before analytics and separate
fixed-inflation real outputs. Same-currency nominal behavior remains compatible
with Version 1.7. Foreign-currency backtests, risk analytics, and strategy
signals may intentionally differ because FX movement is included in the
reporting-currency price path before calculations.

## Current Data Policy

Production analytics are real-market-data-only. Demo, synthetic, proxy,
similar-asset, or fabricated histories are not accepted by API request schemas
and cannot be enabled by hidden request values. When requested coverage is not
available for a required portfolio, benchmark, or defensive series, the API
returns a typed error instead of shortening the simulation period.
