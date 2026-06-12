"""Deterministic fractional-share portfolio backtesting engine."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal, cast

import numpy as np
import pandas as pd

from ai_portfolio_lab.backtesting.costs import TransactionCostModel
from ai_portfolio_lab.backtesting.metrics import (
    PortfolioMetrics,
    calculate_portfolio_metrics,
)
from ai_portfolio_lab.domain.portfolio import PortfolioAllocation

RebalanceFrequency = Literal["none", "monthly", "quarterly", "yearly"]
_WEIGHT_TOLERANCE = 1e-6
_TRANSACTION_COLUMNS = [
    "date",
    "asset",
    "trade_value",
    "shares_delta",
    "price",
    "cost",
    "reason",
]


@dataclass(frozen=True)
class BacktestConfig:
    """Configuration for a v0.3 deterministic portfolio backtest."""

    initial_capital: float
    target_weights: PortfolioAllocation | Mapping[str, float]
    rebalance_frequency: RebalanceFrequency = "none"
    monthly_contribution: float = 0.0
    monthly_withdrawal: float = 0.0
    transaction_cost_rate: float = 0.0
    benchmark_symbol: str | None = None
    risk_free_rate: float = 0.0
    annualization_periods: int = 252

    def __post_init__(self) -> None:
        if self.initial_capital <= 0:
            raise ValueError("Initial capital must be positive.")
        if self.monthly_contribution < 0:
            raise ValueError("Monthly contribution must be non-negative.")
        if self.monthly_withdrawal < 0:
            raise ValueError("Monthly withdrawal must be non-negative.")
        if self.rebalance_frequency not in {"none", "monthly", "quarterly", "yearly"}:
            raise ValueError("Unsupported rebalance frequency.")
        if self.annualization_periods <= 0:
            raise ValueError("Annualization periods must be positive.")

        allocation = (
            self.target_weights
            if isinstance(self.target_weights, PortfolioAllocation)
            else PortfolioAllocation(self.target_weights)
        )
        object.__setattr__(self, "target_weights", allocation)
        TransactionCostModel(self.transaction_cost_rate)


@dataclass(frozen=True)
class BacktestResult:
    """Outputs from a v0.3 portfolio backtest."""

    portfolio_values: pd.Series
    returns: pd.Series
    weights: pd.DataFrame
    transactions: pd.DataFrame
    metrics: PortfolioMetrics
    benchmark_values: pd.Series | None = None


@dataclass(frozen=True)
class _SimulationResult:
    portfolio_values: pd.Series
    returns: pd.Series
    weights: pd.DataFrame
    transactions: pd.DataFrame


def run_backtest(prices: pd.DataFrame, config: BacktestConfig) -> BacktestResult:
    """Run a deterministic fractional-share portfolio backtest."""
    allocation = _as_allocation(config.target_weights)
    _validate_price_data(prices, allocation.assets, config.benchmark_symbol)

    cost_model = TransactionCostModel(config.transaction_cost_rate)
    schedule = _static_weight_schedule(
        dates=pd.DatetimeIndex(prices.index),
        allocation=allocation,
        frequency=config.rebalance_frequency,
    )
    simulation = _simulate_portfolio_with_schedule(
        prices,
        config,
        schedule,
        cost_model,
        rebalance_reason="rebalance",
    )
    metrics = calculate_portfolio_metrics(
        simulation.returns,
        risk_free_rate=config.risk_free_rate,
        annualization_periods=config.annualization_periods,
    )
    benchmark_values = _simulate_benchmark(prices, config, cost_model)

    return BacktestResult(
        portfolio_values=simulation.portfolio_values,
        returns=simulation.returns,
        weights=simulation.weights,
        transactions=simulation.transactions,
        metrics=metrics,
        benchmark_values=benchmark_values,
    )


def run_backtest_with_weight_schedule(
    prices: pd.DataFrame,
    config: BacktestConfig,
    weight_schedule: pd.DataFrame,
) -> BacktestResult:
    """Run a deterministic backtest with explicit target weights by date."""
    schedule = _validate_weight_schedule(weight_schedule, prices)
    assets = tuple(str(column) for column in schedule.columns)
    _validate_price_data(prices, assets, config.benchmark_symbol)

    cost_model = TransactionCostModel(config.transaction_cost_rate)
    simulation = _simulate_portfolio_with_schedule(
        prices,
        config,
        schedule,
        cost_model,
        rebalance_reason="strategy",
    )
    metrics = calculate_portfolio_metrics(
        simulation.returns,
        risk_free_rate=config.risk_free_rate,
        annualization_periods=config.annualization_periods,
    )
    benchmark_values = _simulate_benchmark(prices, config, cost_model)

    return BacktestResult(
        portfolio_values=simulation.portfolio_values,
        returns=simulation.returns,
        weights=simulation.weights,
        transactions=simulation.transactions,
        metrics=metrics,
        benchmark_values=benchmark_values,
    )


def _simulate_portfolio_with_schedule(
    prices: pd.DataFrame,
    config: BacktestConfig,
    weight_schedule: pd.DataFrame,
    cost_model: TransactionCostModel,
    rebalance_reason: str,
) -> _SimulationResult:
    dates = pd.DatetimeIndex(prices.index)
    assets = tuple(str(column) for column in weight_schedule.columns)
    asset_prices = prices.loc[:, list(assets)].astype(float)
    schedule_dates = {pd.Timestamp(date) for date in weight_schedule.index}
    cash_flow_dates = _scheduled_cash_flow_dates(dates, config)

    transactions: list[dict[str, object]] = []
    first_date = pd.Timestamp(dates[0])
    first_prices = cast(pd.Series, asset_prices.loc[first_date])
    zero_values = pd.Series(0.0, index=list(assets), dtype=float)
    current_target_weights = _target_weights_for_date(weight_schedule, first_date)
    first_values = _trade_to_target_values(
        current_values=zero_values,
        available_value=float(config.initial_capital),
        target_weights=current_target_weights,
        prices=first_prices,
        date=first_date,
        reason="initial",
        cost_model=cost_model,
        transactions=transactions,
    )
    shares = first_values / first_prices

    first_value = float(first_values.sum())
    portfolio_values: list[float] = [first_value]
    returns: list[float] = [first_value / float(config.initial_capital) - 1.0]
    weights: list[pd.Series] = [_weights_from_values(first_values)]

    for date in dates[1:]:
        timestamp = pd.Timestamp(date)
        current_prices = cast(pd.Series, asset_prices.loc[timestamp])
        previous_value = portfolio_values[-1]
        pre_event_values = shares * current_prices
        pre_event_value = float(pre_event_values.sum())

        contribution = (
            float(config.monthly_contribution) if timestamp in cash_flow_dates else 0.0
        )
        withdrawal = (
            float(config.monthly_withdrawal) if timestamp in cash_flow_dates else 0.0
        )
        is_schedule_date = timestamp in schedule_dates
        net_external_flow = contribution - withdrawal

        if is_schedule_date:
            current_target_weights = _target_weights_for_date(
                weight_schedule,
                timestamp,
            )
            end_values = _trade_to_target_values(
                current_values=pre_event_values,
                available_value=pre_event_value + net_external_flow,
                target_weights=current_target_weights,
                prices=current_prices,
                date=timestamp,
                reason=rebalance_reason,
                cost_model=cost_model,
                transactions=transactions,
            )
        else:
            end_values = pre_event_values.copy()
            if contribution > 0:
                end_values = _buy_by_target_weights(
                    current_values=end_values,
                    contribution=contribution,
                    target_weights=current_target_weights,
                    prices=current_prices,
                    date=timestamp,
                    cost_model=cost_model,
                    transactions=transactions,
                )
            if withdrawal > 0:
                end_values = _withdraw_pro_rata(
                    current_values=end_values,
                    withdrawal=withdrawal,
                    prices=current_prices,
                    date=timestamp,
                    cost_model=cost_model,
                    transactions=transactions,
                )

        shares = end_values / current_prices
        end_value = float(end_values.sum())
        investment_return = (end_value - net_external_flow) / previous_value - 1.0

        portfolio_values.append(end_value)
        returns.append(float(investment_return))
        weights.append(_weights_from_values(end_values))

    value_series = pd.Series(portfolio_values, index=dates, name="portfolio_value")
    return_series = pd.Series(returns, index=dates, name="return")
    weights_frame = pd.DataFrame(weights, index=dates).loc[:, list(assets)]
    weights_frame.index.name = "date"
    return _SimulationResult(
        portfolio_values=value_series.astype(float),
        returns=return_series.astype(float),
        weights=weights_frame.astype(float),
        transactions=_transactions_frame(transactions),
    )


def _simulate_benchmark(
    prices: pd.DataFrame,
    config: BacktestConfig,
    cost_model: TransactionCostModel,
) -> pd.Series | None:
    if config.benchmark_symbol is None:
        return None

    benchmark_config = BacktestConfig(
        initial_capital=config.initial_capital,
        target_weights={config.benchmark_symbol: 1.0},
        rebalance_frequency="none",
        monthly_contribution=config.monthly_contribution,
        monthly_withdrawal=config.monthly_withdrawal,
        transaction_cost_rate=cost_model.rate,
        benchmark_symbol=None,
        risk_free_rate=config.risk_free_rate,
        annualization_periods=config.annualization_periods,
    )
    benchmark_allocation = _as_allocation(benchmark_config.target_weights)
    benchmark_simulation = _simulate_portfolio(
        prices,
        benchmark_config,
        benchmark_allocation,
        cost_model,
    )
    return benchmark_simulation.portfolio_values.rename("benchmark_value")


def _simulate_portfolio(
    prices: pd.DataFrame,
    config: BacktestConfig,
    allocation: PortfolioAllocation,
    cost_model: TransactionCostModel,
) -> _SimulationResult:
    schedule = _static_weight_schedule(
        dates=pd.DatetimeIndex(prices.index),
        allocation=allocation,
        frequency=config.rebalance_frequency,
    )
    return _simulate_portfolio_with_schedule(
        prices,
        config,
        schedule,
        cost_model,
        rebalance_reason="rebalance",
    )


def _trade_to_target_values(
    *,
    current_values: pd.Series,
    available_value: float,
    target_weights: pd.Series,
    prices: pd.Series,
    date: pd.Timestamp,
    reason: str,
    cost_model: TransactionCostModel,
    transactions: list[dict[str, object]],
) -> pd.Series:
    if available_value <= 0:
        raise ValueError("Portfolio value must remain positive after cash flows.")

    target_weights = target_weights.reindex(current_values.index).astype(float)
    final_value = _solve_final_target_value(
        current_values=current_values,
        target_weights=target_weights,
        available_value=available_value,
        cost_rate=cost_model.rate,
    )
    target_values = target_weights * final_value
    trade_values = target_values - current_values
    _append_transactions(
        transactions,
        date=date,
        trade_values=trade_values,
        prices=prices,
        cost_model=cost_model,
        reason=reason,
    )
    return target_values.astype(float)


def _buy_by_target_weights(
    *,
    current_values: pd.Series,
    contribution: float,
    target_weights: pd.Series,
    prices: pd.Series,
    date: pd.Timestamp,
    cost_model: TransactionCostModel,
    transactions: list[dict[str, object]],
) -> pd.Series:
    gross_trade_value = contribution / (1.0 + cost_model.rate)
    target_weights = target_weights.reindex(current_values.index).astype(float)
    trade_values = target_weights * gross_trade_value
    _append_transactions(
        transactions,
        date=date,
        trade_values=trade_values,
        prices=prices,
        cost_model=cost_model,
        reason="contribution",
    )
    return (current_values + trade_values).astype(float)


def _withdraw_pro_rata(
    *,
    current_values: pd.Series,
    withdrawal: float,
    prices: pd.Series,
    date: pd.Timestamp,
    cost_model: TransactionCostModel,
    transactions: list[dict[str, object]],
) -> pd.Series:
    current_total = float(current_values.sum())
    gross_sale = withdrawal / (1.0 - cost_model.rate)
    if gross_sale > current_total:
        raise ValueError("Withdrawal cannot be funded without negative holdings.")

    trade_values = -(current_values / current_total) * gross_sale
    end_values = current_values + trade_values
    if (end_values < -1e-9).any():
        raise ValueError("Withdrawal would create negative holdings.")

    _append_transactions(
        transactions,
        date=date,
        trade_values=trade_values,
        prices=prices,
        cost_model=cost_model,
        reason="withdrawal",
    )
    return end_values.clip(lower=0.0).astype(float)


def _static_weight_schedule(
    *,
    dates: pd.DatetimeIndex,
    allocation: PortfolioAllocation,
    frequency: RebalanceFrequency,
) -> pd.DataFrame:
    schedule_dates = [pd.Timestamp(dates[0])]
    schedule_dates.extend(sorted(_scheduled_rebalance_dates(dates, frequency)))
    weights = allocation.as_series()
    rows = [weights for _ in schedule_dates]
    schedule = pd.DataFrame(rows, index=pd.DatetimeIndex(schedule_dates))
    schedule.index.name = "date"
    return schedule.astype(float)


def _validate_weight_schedule(
    weight_schedule: pd.DataFrame,
    prices: pd.DataFrame,
) -> pd.DataFrame:
    if prices.empty:
        raise ValueError("Price data cannot be empty.")
    if not isinstance(prices.index, pd.DatetimeIndex):
        raise ValueError("Price data index must be a DatetimeIndex.")
    if weight_schedule.empty:
        raise ValueError("Weight schedule cannot be empty.")
    if not isinstance(weight_schedule.index, pd.DatetimeIndex):
        raise ValueError("Weight schedule index must be a DatetimeIndex.")
    if weight_schedule.index.has_duplicates:
        raise ValueError("Weight schedule cannot contain duplicate dates.")
    if not weight_schedule.index.is_monotonic_increasing:
        raise ValueError("Weight schedule must be sorted ascending.")
    if len(weight_schedule.columns) == 0:
        raise ValueError("Weight schedule must contain at least one asset.")

    columns = [str(column).strip() for column in weight_schedule.columns]
    if any(not column for column in columns):
        raise ValueError("Weight schedule contains an empty asset symbol.")
    if len(set(columns)) != len(columns):
        raise ValueError("Weight schedule contains duplicate asset columns.")

    schedule = weight_schedule.copy()
    schedule.columns = columns
    schedule.index = pd.DatetimeIndex(schedule.index)
    schedule.index.name = "date"

    price_dates = pd.DatetimeIndex(prices.index)
    missing_dates = schedule.index.difference(price_dates)
    if not missing_dates.empty:
        raise ValueError("Weight schedule dates must exist in price data.")
    if pd.Timestamp(schedule.index[0]) != pd.Timestamp(price_dates[0]):
        raise ValueError("Weight schedule must include the first price date.")

    numeric_schedule = schedule.astype(float)
    if numeric_schedule.isna().any().any():
        raise ValueError("Weight schedule cannot contain missing values.")
    values = numeric_schedule.to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("Weight schedule cannot contain non-finite values.")
    if (values < -_WEIGHT_TOLERANCE).any():
        raise ValueError("Weight schedule weights must be non-negative.")

    row_sums = numeric_schedule.sum(axis=1).to_numpy(dtype=float)
    if not np.allclose(row_sums, 1.0, atol=_WEIGHT_TOLERANCE):
        raise ValueError("Weight schedule rows must sum to 1.0.")

    return numeric_schedule.clip(lower=0.0).astype(float)


def _target_weights_for_date(
    weight_schedule: pd.DataFrame,
    date: pd.Timestamp,
) -> pd.Series:
    target_weights = cast(pd.Series, weight_schedule.loc[date]).astype(float)
    target_weights.name = "target_weight"
    return target_weights


def _solve_final_target_value(
    *,
    current_values: pd.Series,
    target_weights: pd.Series,
    available_value: float,
    cost_rate: float,
) -> float:
    if cost_rate == 0.0:
        return available_value

    low = 0.0
    high = available_value
    for _ in range(100):
        midpoint = (low + high) / 2.0
        turnover = float((target_weights * midpoint - current_values).abs().sum())
        required_value = midpoint + cost_rate * turnover
        if required_value > available_value:
            high = midpoint
        else:
            low = midpoint
    return low


def _append_transactions(
    transactions: list[dict[str, object]],
    *,
    date: pd.Timestamp,
    trade_values: pd.Series,
    prices: pd.Series,
    cost_model: TransactionCostModel,
    reason: str,
) -> None:
    for asset, trade_value in trade_values.items():
        signed_trade_value = float(trade_value)
        if abs(signed_trade_value) < 1e-12:
            continue
        price = float(prices[str(asset)])
        transactions.append(
            {
                "date": date,
                "asset": str(asset),
                "trade_value": signed_trade_value,
                "shares_delta": signed_trade_value / price,
                "price": price,
                "cost": cost_model.calculate(signed_trade_value),
                "reason": reason,
            }
        )


def _scheduled_cash_flow_dates(
    dates: pd.DatetimeIndex,
    config: BacktestConfig,
) -> set[pd.Timestamp]:
    if config.monthly_contribution == 0 and config.monthly_withdrawal == 0:
        return set()
    return _first_dates_after_initial_period(dates, "M")


def _scheduled_rebalance_dates(
    dates: pd.DatetimeIndex,
    frequency: RebalanceFrequency,
) -> set[pd.Timestamp]:
    if frequency == "none":
        return set()
    if frequency == "monthly":
        return _first_dates_after_initial_period(dates, "M")
    if frequency == "quarterly":
        return _first_dates_after_initial_period(dates, "Q")
    return _first_dates_after_initial_period(dates, "Y")


def _first_dates_after_initial_period(
    dates: pd.DatetimeIndex,
    period_frequency: Literal["M", "Q", "Y"],
) -> set[pd.Timestamp]:
    first_dates: dict[object, pd.Timestamp] = {}
    initial_period = pd.Timestamp(dates[0]).to_period(period_frequency)
    for date in dates[1:]:
        timestamp = pd.Timestamp(date)
        period = timestamp.to_period(period_frequency)
        if period == initial_period:
            continue
        first_dates.setdefault(period, timestamp)
    return set(first_dates.values())


def _weights_from_values(values: pd.Series) -> pd.Series:
    total_value = float(values.sum())
    if total_value <= 0:
        raise ValueError("Portfolio value must remain positive.")
    return (values / total_value).astype(float)


def _transactions_frame(transactions: list[dict[str, object]]) -> pd.DataFrame:
    if not transactions:
        frame = pd.DataFrame(columns=_TRANSACTION_COLUMNS)
    else:
        frame = pd.DataFrame(transactions, columns=_TRANSACTION_COLUMNS)
    if not frame.empty:
        frame["date"] = pd.to_datetime(frame["date"])
        numeric_columns = ["trade_value", "shares_delta", "price", "cost"]
        frame[numeric_columns] = frame[numeric_columns].astype(float)
    return frame


def _validate_price_data(
    prices: pd.DataFrame,
    assets: tuple[str, ...],
    benchmark_symbol: str | None,
) -> None:
    if prices.empty:
        raise ValueError("Price data cannot be empty.")
    if not isinstance(prices.index, pd.DatetimeIndex):
        raise ValueError("Price data index must be a DatetimeIndex.")
    if prices.index.has_duplicates:
        raise ValueError("Price data cannot contain duplicate dates.")
    if not prices.index.is_monotonic_increasing:
        raise ValueError("Price data must be sorted ascending.")

    required_assets_list = list(assets)
    if benchmark_symbol is not None:
        required_assets_list.append(benchmark_symbol)
    required_assets = tuple(dict.fromkeys(required_assets_list))
    missing_assets = [asset for asset in required_assets if asset not in prices.columns]
    if missing_assets:
        raise ValueError(f"Missing assets in price data: {', '.join(missing_assets)}.")

    selected = prices.loc[:, list(required_assets)].astype(float)
    if selected.isna().any().any():
        raise ValueError("Backtest price data cannot contain missing values.")
    values = selected.to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("Backtest price data cannot contain non-finite values.")
    if (values <= 0).any():
        raise ValueError("Backtest price data must contain positive prices.")


def _as_allocation(
    allocation: PortfolioAllocation | Mapping[str, float],
) -> PortfolioAllocation:
    if isinstance(allocation, PortfolioAllocation):
        return allocation
    return PortfolioAllocation(allocation)
