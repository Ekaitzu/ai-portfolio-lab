# AGENTS.md - AI Portfolio Lab

## Project Identity

This repository contains AI Portfolio Lab, an educational Python and Streamlit
application for portfolio analysis, backtesting, risk visualization, goal
simulation, and later ML-based market regime research.

This project is not a trading bot, broker integration, or regulated financial
advisory product.

## Core Principles

- Build a modular monolith.
- Keep financial logic inside the Python package under `src/ai_portfolio_lab/`.
- Keep Streamlit pages thin: UI code should call existing package functions,
  not implement financial calculations directly.
- Prefer simple, testable, deterministic code.
- Do not add unnecessary dependencies.
- Do not connect to brokers.
- Do not implement automatic order execution.
- Do not present outputs as personalized financial advice.
- Always explain assumptions and limitations when relevant.

## Engineering Standards

All production code must:

- use type hints;
- pass `ruff check .`;
- pass `ruff format --check .`;
- pass `mypy src`;
- pass `pytest`;
- include tests for financial calculations when financial calculations exist;
- avoid hidden side effects;
- avoid hardcoded absolute paths;
- use clear domain names.

## Financial Correctness Rules

- Backtests must not use future information.
- Time series validation must respect chronological order.
- Do not use random `train_test_split(shuffle=True)` for financial time series.
- Metrics such as CAGR, volatility, drawdown, Sharpe, Sortino, and Calmar must
  have unit tests with known expected results.
- Prefer adjusted prices when dealing with market data.
- Always compare strategies against a benchmark.
- Avoid overfitting and do not optimize until a backtest looks good.

## Workflow

For every requested task:

1. First explain the implementation plan.
2. List the files you expect to modify.
3. Wait for approval before coding, unless explicitly told to proceed directly.
4. After coding, run the full quality gate:
   - `ruff check .`
   - `ruff format --check .`
   - `mypy src`
   - `pytest`
5. Summarize what changed, what was tested, and any limitations.

## Definition Of Done

A task is complete only when:

- the requested functionality is implemented;
- tests exist and pass;
- linting passes;
- formatting passes;
- typing passes;
- documentation or README notes are updated when needed;
- the implementation does not violate the project scope;
- no unrelated files were modified.
