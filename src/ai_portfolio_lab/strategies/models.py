"""Typed models for educational strategy comparison."""

from dataclasses import dataclass
from typing import Literal

import pandas as pd

from ai_portfolio_lab.backtesting import BacktestResult, RebalanceFrequency

StrategyType = Literal[
    "buy-and-hold",
    "periodic-rebalance",
    "momentum-12m",
    "trend-following",
    "volatility-targeting",
    "inverse-volatility",
]


@dataclass(frozen=True)
class StrategyParameters:
    """Parameters for a simple educational strategy."""

    strategy_type: StrategyType
    rebalance_frequency: RebalanceFrequency = "monthly"
    lookback_periods: int = 252
    top_n: int = 1
    trend_window: int = 200
    volatility_window: int = 63
    target_volatility: float = 0.10
    cash_like_asset: str | None = None

    def __post_init__(self) -> None:
        if self.rebalance_frequency not in {"none", "monthly", "quarterly", "yearly"}:
            raise ValueError("Unsupported rebalance frequency.")
        if self.lookback_periods <= 0:
            raise ValueError("lookback_periods must be positive.")
        if self.top_n <= 0:
            raise ValueError("top_n must be positive.")
        if self.trend_window <= 1:
            raise ValueError("trend_window must be greater than 1.")
        if self.volatility_window <= 1:
            raise ValueError("volatility_window must be greater than 1.")
        if self.target_volatility <= 0:
            raise ValueError("target_volatility must be positive.")
        if self.cash_like_asset is not None and not self.cash_like_asset.strip():
            raise ValueError("cash_like_asset cannot be blank.")


@dataclass(frozen=True)
class StrategyRun:
    """One strategy schedule and executed backtest result."""

    strategy_type: StrategyType
    name: str
    parameters: StrategyParameters
    weight_schedule: pd.DataFrame
    result: BacktestResult


@dataclass(frozen=True)
class StrategyComparisonResult:
    """Multiple strategy runs and their comparison table."""

    runs: tuple[StrategyRun, ...]
    comparison: pd.DataFrame
