"""Input validation and configuration helpers for the Streamlit UI."""

from collections.abc import Mapping
from datetime import date
from typing import Any

from ai_portfolio_lab.backtesting import BacktestConfig, RebalanceFrequency
from ai_portfolio_lab.domain import PortfolioAllocation


def validate_weight_inputs(
    weights: Mapping[str, Any],
    tolerance: float = 1e-6,
) -> dict[str, float]:
    """Validate decimal portfolio weights before building a backtest config."""
    if not weights:
        raise ValueError("Select at least one asset.")

    normalized: dict[str, float] = {}
    for asset, raw_weight in weights.items():
        symbol = str(asset).strip()
        if not symbol:
            raise ValueError("Asset symbols cannot be empty.")
        try:
            weight = float(raw_weight)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Weight for {symbol} must be numeric.") from exc
        if weight < 0:
            raise ValueError(f"Weight for {symbol} must be non-negative.")
        normalized[symbol] = weight

    total_weight = sum(normalized.values())
    if total_weight <= 0:
        raise ValueError("At least one portfolio weight must be greater than zero.")
    if abs(total_weight - 1.0) > tolerance:
        raise ValueError("Portfolio weights must sum to 100%.")

    return normalized


def normalize_percentage_inputs(
    weights_percent: Mapping[str, Any],
    transaction_cost_percent: float = 0.0,
) -> tuple[dict[str, float], float]:
    """Convert percentage inputs from the UI into decimal values."""
    try:
        transaction_cost_rate = float(transaction_cost_percent) / 100.0
    except (TypeError, ValueError) as exc:
        raise ValueError("Transaction cost must be numeric.") from exc
    if transaction_cost_rate < 0:
        raise ValueError("Transaction cost must be non-negative.")

    decimal_weights: dict[str, float] = {}
    for asset, raw_weight in weights_percent.items():
        try:
            decimal_weights[str(asset).strip()] = float(raw_weight) / 100.0
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Weight for {asset} must be numeric.") from exc

    return decimal_weights, transaction_cost_rate


def build_backtest_config(
    *,
    initial_capital: float,
    weights: Mapping[str, Any],
    rebalance_frequency: RebalanceFrequency = "none",
    monthly_contribution: float = 0.0,
    monthly_withdrawal: float = 0.0,
    transaction_cost_rate: float = 0.0,
    benchmark_symbol: str | None = None,
) -> BacktestConfig:
    """Build a v0.3 backtest config from already-normalized UI inputs."""
    validated_weights = validate_weight_inputs(weights)
    return BacktestConfig(
        initial_capital=float(initial_capital),
        target_weights=PortfolioAllocation(validated_weights),
        rebalance_frequency=rebalance_frequency,
        monthly_contribution=float(monthly_contribution),
        monthly_withdrawal=float(monthly_withdrawal),
        transaction_cost_rate=float(transaction_cost_rate),
        benchmark_symbol=benchmark_symbol,
    )


def validate_date_range(start_date: date, end_date: date) -> None:
    """Validate that a selected date range can support a backtest."""
    if start_date >= end_date:
        raise ValueError("Start date must be before end date.")
