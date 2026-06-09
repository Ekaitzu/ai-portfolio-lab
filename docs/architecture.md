# Architecture

AI Portfolio Lab starts as a modular monolith.

## Boundaries

- `src/ai_portfolio_lab/` contains typed application and domain code.
- `src/ai_portfolio_lab/data/` contains market data loading, cleaning,
  alignment, return, and cache helpers.
- `src/ai_portfolio_lab/backtesting/` contains deterministic portfolio
  simulation, transaction costs, and portfolio-level metrics.
- `src/ai_portfolio_lab/domain/` contains shared allocation objects.
- `src/ai_portfolio_lab/risk/` contains drawdown, worst-period, rolling,
  stress-test, exposure, and concentration helpers.
- `src/ai_portfolio_lab/ui/` contains input validation and presentation helpers
  used by Streamlit pages.
- `app/` contains Streamlit UI entrypoints.
- `tests/` contains automated tests.
- `docs/` contains concise product, architecture, roadmap, and finance notes.

Streamlit pages should stay thin and call tested package functions. Financial
logic belongs in the package, not directly in UI code.

Version 0.5 contains a thin Streamlit MVP with a Risk Dashboard over the latest
backtest result. It does not include Strategy Lab, optimization, ML, broker
integration, API services, Docker setup, or microservices.
