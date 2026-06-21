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
- Run deterministic historical simulations through the existing Python engine.
- Review key metrics, portfolio value, annual returns, realized weights, and
  transactions.
- Review risk views: drawdown, worst periods, rolling risk, stress scenarios,
  exposure, and concentration.
- Compare simple educational strategy rules generated without lookahead.
- Use deterministic artificial demo data by default in the web app.
- Use live historical data with local caching or saved cache-only data when
  explicitly selected.
- Read contextual explanations for displayed metrics, risk views, strategy
  rules, advanced settings, and glossary terms.

## Out Of Scope

No investment recommendations, ML, prediction models, broker integration,
automatic trading, authentication, databases, deployment, Docker, payments,
taxes, leverage, shorting, or advanced execution modeling.

## Version 1.3

Version 1.3 adds data-source selection for deterministic demo data, live
historical provider data with cache, and saved cache-only data. API responses
include provenance metadata without changing numerical result meaning.
