# Architecture

AI Portfolio Lab starts as a modular monolith.

## Boundaries

- `src/ai_portfolio_lab/` contains typed application and domain code.
- `src/ai_portfolio_lab/data/` contains market data loading, cleaning,
  alignment, return, and cache helpers.
- `app/` contains Streamlit UI entrypoints.
- `tests/` contains automated tests.
- `docs/` contains concise product, architecture, roadmap, and finance notes.

Streamlit pages should stay thin and call tested package functions. Financial
logic belongs in the package, not directly in UI code.

Version 0.2 contains only the data engine. It does not include portfolio
backtesting, portfolio metrics, strategy logic, optimization, ML, broker
integration, API services, Docker setup, or microservices.
