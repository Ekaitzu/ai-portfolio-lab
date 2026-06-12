"""Strategy comparison runner built on the backtesting engine."""

from collections.abc import Sequence

import pandas as pd

from ai_portfolio_lab.backtesting import (
    BacktestConfig,
    run_backtest_with_weight_schedule,
)
from ai_portfolio_lab.domain import PortfolioAllocation
from ai_portfolio_lab.strategies.models import (
    StrategyComparisonResult,
    StrategyParameters,
    StrategyRun,
)
from ai_portfolio_lab.strategies.schedules import (
    generate_buy_and_hold_weights,
    generate_inverse_volatility_weights,
    generate_momentum_weights,
    generate_periodic_rebalance_weights,
    generate_trend_following_weights,
    generate_volatility_target_weights,
)


def run_strategy_comparison(
    prices: pd.DataFrame,
    config: BacktestConfig,
    strategies: Sequence[StrategyParameters],
) -> StrategyComparisonResult:
    """Run selected educational strategies on already-cleaned price data."""
    if not strategies:
        raise ValueError("Select at least one strategy.")

    base_weights = _base_weights_from_config(config)
    runs: list[StrategyRun] = []
    for parameters in strategies:
        schedule = _generate_schedule(prices, base_weights, parameters)
        result = run_backtest_with_weight_schedule(prices, config, schedule)
        runs.append(
            StrategyRun(
                strategy_type=parameters.strategy_type,
                name=strategy_display_name(parameters),
                parameters=parameters,
                weight_schedule=schedule,
                result=result,
            )
        )

    return StrategyComparisonResult(
        runs=tuple(runs),
        comparison=_build_comparison_frame(tuple(runs)),
    )


def strategy_display_name(parameters: StrategyParameters) -> str:
    """Return a concise educational display name for a strategy."""
    names = {
        "buy-and-hold": "Buy & Hold",
        "periodic-rebalance": "Periodic Rebalance",
        "momentum-12m": "12-Month Momentum",
        "trend-following": "Simple Trend Following",
        "volatility-targeting": "Volatility Targeting",
        "inverse-volatility": "Inverse-Volatility",
    }
    return names[parameters.strategy_type]


def _base_weights_from_config(config: BacktestConfig) -> dict[str, float]:
    target_weights = config.target_weights
    if isinstance(target_weights, PortfolioAllocation):
        return dict(target_weights.weights)
    return {str(asset): float(weight) for asset, weight in target_weights.items()}


def _generate_schedule(
    prices: pd.DataFrame,
    base_weights: dict[str, float],
    parameters: StrategyParameters,
) -> pd.DataFrame:
    if parameters.strategy_type == "buy-and-hold":
        return generate_buy_and_hold_weights(prices, base_weights)
    if parameters.strategy_type == "periodic-rebalance":
        return generate_periodic_rebalance_weights(
            prices,
            base_weights,
            frequency=parameters.rebalance_frequency,
        )
    if parameters.strategy_type == "momentum-12m":
        return generate_momentum_weights(
            prices,
            base_weights,
            lookback_periods=parameters.lookback_periods,
            top_n=parameters.top_n,
            frequency=parameters.rebalance_frequency,
        )
    if parameters.strategy_type == "trend-following":
        return generate_trend_following_weights(
            prices,
            base_weights,
            trend_window=parameters.trend_window,
            cash_like_asset=parameters.cash_like_asset,
            frequency=parameters.rebalance_frequency,
        )
    if parameters.strategy_type == "volatility-targeting":
        return generate_volatility_target_weights(
            prices,
            base_weights,
            volatility_window=parameters.volatility_window,
            target_volatility=parameters.target_volatility,
            cash_like_asset=parameters.cash_like_asset,
            frequency=parameters.rebalance_frequency,
        )
    return generate_inverse_volatility_weights(
        prices,
        base_weights,
        volatility_window=parameters.volatility_window,
        frequency=parameters.rebalance_frequency,
    )


def _build_comparison_frame(runs: tuple[StrategyRun, ...]) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for run in runs:
        metrics = run.result.metrics
        portfolio_values = run.result.portfolio_values
        initial_value = float(portfolio_values.iloc[0])
        final_value = float(portfolio_values.iloc[-1])
        transaction_costs = (
            0.0
            if run.result.transactions.empty
            else float(run.result.transactions["cost"].sum())
        )
        rows.append(
            {
                "strategy": run.name,
                "final_value": final_value,
                "total_return": final_value / initial_value - 1.0,
                "cagr": metrics.cagr,
                "annualized_volatility": metrics.annualized_volatility,
                "max_drawdown": metrics.max_drawdown,
                "sharpe_ratio": metrics.sharpe_ratio,
                "sortino_ratio": metrics.sortino_ratio,
                "calmar_ratio": metrics.calmar_ratio,
                "transaction_costs": transaction_costs,
            }
        )
    return pd.DataFrame(rows)
