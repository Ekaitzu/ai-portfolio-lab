import pandas as pd

from ai_portfolio_lab.backtesting import BacktestConfig
from ai_portfolio_lab.strategies import (
    StrategyParameters,
    run_strategy_comparison,
)


def test_run_strategy_comparison_returns_runs_and_comparison_table() -> None:
    prices = pd.DataFrame(
        {
            "SPY": [100.0, 110.0, 121.0],
            "QQQ": [100.0, 100.0, 100.0],
        },
        index=pd.date_range("2024-01-31", periods=3, freq="ME", name="date"),
    )
    config = BacktestConfig(
        initial_capital=1_000.0,
        target_weights={"SPY": 0.5, "QQQ": 0.5},
    )

    comparison = run_strategy_comparison(
        prices,
        config,
        [
            StrategyParameters(strategy_type="buy-and-hold"),
            StrategyParameters(strategy_type="periodic-rebalance"),
        ],
    )

    assert [run.name for run in comparison.runs] == [
        "Buy & Hold",
        "Periodic Rebalance",
    ]
    assert comparison.comparison["strategy"].tolist() == [
        "Buy & Hold",
        "Periodic Rebalance",
    ]
    assert {
        "final_value",
        "total_return",
        "cagr",
        "annualized_volatility",
        "max_drawdown",
        "transaction_costs",
    }.issubset(comparison.comparison.columns)
