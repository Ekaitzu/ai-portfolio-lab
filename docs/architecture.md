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
- `src/ai_portfolio_lab/strategies/` contains educational strategy schedule
  generation and comparison helpers.
- `src/ai_portfolio_lab/ui/` contains input validation, theme, reusable
  components, shared copy, table formatting, and presentation helpers used by
  Streamlit pages.
- `app/` contains Streamlit UI entrypoints.
- `tests/` contains automated tests.
- `docs/` contains concise product, architecture, roadmap, and finance notes.

Streamlit pages should stay thin and call tested package functions. Financial
logic belongs in the package, not directly in UI code.

Version 0.7 contains a redesigned thin Streamlit product UI over the latest
setup, simulation, risk, and strategy workflows. It does not change financial
calculation behavior or include optimization, ML, broker integration, API
services, Docker setup, or microservices.
