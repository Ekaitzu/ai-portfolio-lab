"""Shared backend service helpers for API routes."""

from dataclasses import dataclass

import pandas as pd

from ai_portfolio_lab.backtesting import BacktestConfig, BacktestResult, run_backtest
from ai_portfolio_lab.data import load_price_history, make_demo_price_frame
from backend.api.schemas.backtest import BacktestRequest


@dataclass(frozen=True)
class SimulationContext:
    """Prepared inputs and result for endpoints built on a portfolio backtest."""

    prices: pd.DataFrame
    config: BacktestConfig
    result: BacktestResult
    used_demo_data: bool


def load_prices_for_request(request: BacktestRequest) -> pd.DataFrame:
    """Load cleaned prices for an API request using the selected data mode."""
    if request.data_mode == "demo":
        return make_demo_price_frame(
            request.symbols,
            start=request.start_date,
            end=request.end_date,
        )
    return load_price_history(
        symbols=request.symbols,
        start=request.start_date,
        end=request.end_date,
        use_cache=True,
    )


def build_backtest_config(request: BacktestRequest) -> BacktestConfig:
    """Build an engine config from validated API request fields."""
    return BacktestConfig(
        initial_capital=request.initial_capital,
        target_weights=request.weights,
        rebalance_frequency=request.rebalance_frequency,
        monthly_contribution=request.monthly_contribution,
        monthly_withdrawal=request.monthly_withdrawal,
        transaction_cost_rate=request.transaction_cost_rate,
        benchmark_symbol=request.benchmark_symbol,
    )


def prepare_simulation(request: BacktestRequest) -> SimulationContext:
    """Load prices and run the existing backtesting engine."""
    prices = load_prices_for_request(request)
    config = build_backtest_config(request)
    result = run_backtest(prices, config)
    return SimulationContext(
        prices=prices,
        config=config,
        result=result,
        used_demo_data=request.data_mode == "demo",
    )
