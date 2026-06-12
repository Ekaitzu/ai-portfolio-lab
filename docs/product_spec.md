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

## Out Of Scope

No investment recommendations, ML, prediction models, broker integration,
automatic trading, authentication, databases, deployment, Docker, payments,
taxes, leverage, shorting, or advanced execution modeling.

## Version 1.0

Version 1.0 makes `frontend/ + backend/api/` the primary UI and documents
Streamlit as legacy. It improves layout, navigation, empty/loading/error states,
metric cards, charts, tables, and educational copy without changing calculation
behavior.
