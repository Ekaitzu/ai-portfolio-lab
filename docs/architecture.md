# Architecture

AI Portfolio Lab starts as a modular monolith.

## Boundaries

- `src/ai_portfolio_lab/` contains typed application and domain code.
- `app/` contains Streamlit UI entrypoints.
- `tests/` contains automated tests.
- `docs/` contains concise product, architecture, roadmap, and finance notes.

Streamlit pages should stay thin and call tested package functions. Financial
logic belongs in the package, not directly in UI code.

Version 0.1 contains no financial engine, data layer, backtesting layer, ML
layer, broker integration, API service, Docker setup, or microservices.
