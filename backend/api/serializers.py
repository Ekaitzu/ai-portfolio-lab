"""Serialization helpers for pandas-backed API responses."""

import math
from typing import cast

import pandas as pd

from ai_portfolio_lab.backtesting import BacktestResult
from ai_portfolio_lab.risk import DrawdownPeriod
from ai_portfolio_lab.strategies import StrategyComparisonResult
from backend.api.schemas.backtest import (
    AnnualReturnPoint,
    BacktestResponse,
    MetricsResponse,
    TimeSeriesPoint,
    TransactionPoint,
    WeightPoint,
)
from backend.api.schemas.common import DataMode, DataSourceResponse
from backend.api.schemas.risk import (
    ConcentrationResponse,
    DrawdownPeriodResponse,
    ExposureResponse,
    PeriodReturnResponse,
    RiskResponse,
    StressTestResponse,
)
from backend.api.schemas.strategies import (
    StrategyComparisonResponse,
    StrategyComparisonRow,
    StrategyRunResponse,
)
from backend.api.services import DataSourceMetadata


def serialize_backtest_result(
    result: BacktestResult,
    *,
    data_mode: DataMode,
    used_demo_data: bool,
    data_source: DataSourceMetadata,
) -> BacktestResponse:
    """Serialize a backtest result into the public API response model."""
    return BacktestResponse(
        data_mode=data_mode,
        used_demo_data=used_demo_data,
        data_source=data_source_to_response(data_source),
        portfolio_values=series_to_points(result.portfolio_values),
        returns=series_to_points(result.returns),
        weights=weights_to_points(result.weights),
        transactions=transactions_to_points(result.transactions),
        metrics=MetricsResponse(
            cagr=_finite_float(result.metrics.cagr),
            annualized_volatility=_finite_float(result.metrics.annualized_volatility),
            max_drawdown=_finite_float(result.metrics.max_drawdown),
            sharpe_ratio=_finite_float(result.metrics.sharpe_ratio),
            sortino_ratio=_finite_float(result.metrics.sortino_ratio),
            calmar_ratio=_finite_float(result.metrics.calmar_ratio),
        ),
        annual_returns=annual_returns_to_points(result.metrics.annual_returns),
        benchmark_values=(
            None
            if result.benchmark_values is None
            else series_to_points(result.benchmark_values)
        ),
    )


def data_source_to_response(data_source: DataSourceMetadata) -> DataSourceResponse:
    """Serialize data provenance metadata for public API responses."""
    return DataSourceResponse(
        requested_mode=data_source.requested_mode,
        actual_source=data_source.actual_source,
        provider=data_source.provider,
        cache_hit=data_source.cache_hit,
        retrieved_at=data_source.retrieved_at,
        requested_symbols=data_source.requested_symbols,
        returned_symbols=data_source.returned_symbols,
        requested_start_date=data_source.requested_start_date,
        requested_end_date=data_source.requested_end_date,
        actual_start_date=data_source.actual_start_date,
        actual_end_date=data_source.actual_end_date,
        warnings=data_source.warnings,
    )


def series_to_points(series: pd.Series) -> list[TimeSeriesPoint]:
    """Serialize a pandas Series indexed by dates."""
    points: list[TimeSeriesPoint] = []
    for index_value, value in series.items():
        points.append(
            TimeSeriesPoint(
                date=_date_to_string(index_value),
                value=_finite_float(value),
            )
        )
    return points


def weights_to_points(weights: pd.DataFrame) -> list[WeightPoint]:
    """Serialize a realized-weights DataFrame."""
    points: list[WeightPoint] = []
    for index_value, row in weights.iterrows():
        points.append(
            WeightPoint(
                date=_date_to_string(index_value),
                weights={
                    str(column): _finite_float(value) for column, value in row.items()
                },
            )
        )
    return points


def annual_returns_to_points(series: pd.Series) -> list[AnnualReturnPoint]:
    """Serialize annual returns indexed by year."""
    points: list[AnnualReturnPoint] = []
    for year, value in series.items():
        points.append(
            AnnualReturnPoint(
                year=int(str(year)),
                value=_finite_float(value),
            )
        )
    return points


def transactions_to_points(transactions: pd.DataFrame) -> list[TransactionPoint]:
    """Serialize a transaction log DataFrame."""
    points: list[TransactionPoint] = []
    for _, row in transactions.iterrows():
        points.append(
            TransactionPoint(
                date=_date_to_string(row["date"]),
                asset=str(row["asset"]),
                trade_value=_finite_float(row["trade_value"]),
                shares_delta=_finite_float(row["shares_delta"]),
                price=_finite_float(row["price"]),
                cost=_finite_float(row["cost"]),
                reason=str(row["reason"]),
            )
        )
    return points


def serialize_risk_response(
    *,
    data_mode: DataMode,
    used_demo_data: bool,
    data_source: DataSourceMetadata,
    drawdown: pd.Series,
    max_drawdown_period: DrawdownPeriod,
    top_drawdown_periods: pd.DataFrame,
    worst_months: pd.DataFrame,
    worst_years: pd.DataFrame,
    rolling_volatility: pd.Series,
    rolling_correlation: pd.Series | None,
    stress_tests: pd.DataFrame,
    exposure_by_asset_class: pd.DataFrame,
    exposure_by_region: pd.DataFrame,
    exposure_by_style: pd.DataFrame,
    concentration: pd.DataFrame,
) -> RiskResponse:
    """Serialize risk analysis outputs for the public API."""
    return RiskResponse(
        data_mode=data_mode,
        used_demo_data=used_demo_data,
        data_source=data_source_to_response(data_source),
        drawdown=series_to_points(drawdown),
        max_drawdown_period=drawdown_period_to_response(max_drawdown_period),
        top_drawdown_periods=drawdown_periods_to_responses(top_drawdown_periods),
        worst_months=period_returns_to_responses(worst_months),
        worst_years=period_returns_to_responses(worst_years),
        rolling_volatility=series_to_points(rolling_volatility.dropna()),
        rolling_correlation=(
            None
            if rolling_correlation is None
            else series_to_points(rolling_correlation.dropna())
        ),
        stress_tests=stress_tests_to_responses(stress_tests),
        exposure_by_asset_class=exposure_to_responses(exposure_by_asset_class),
        exposure_by_region=exposure_to_responses(exposure_by_region),
        exposure_by_style=exposure_to_responses(exposure_by_style),
        concentration=concentration_to_responses(concentration),
    )


def drawdown_period_to_response(period: DrawdownPeriod) -> DrawdownPeriodResponse:
    """Serialize a drawdown period dataclass."""
    return DrawdownPeriodResponse(
        start=_date_to_string(period.start),
        trough=_date_to_string(period.trough),
        recovery=None if period.recovery is None else _date_to_string(period.recovery),
        depth=_finite_float(period.depth),
        duration_days=period.duration_days,
        recovered=period.recovered,
    )


def drawdown_periods_to_responses(frame: pd.DataFrame) -> list[DrawdownPeriodResponse]:
    """Serialize a drawdown-period table."""
    responses: list[DrawdownPeriodResponse] = []
    for _, row in frame.iterrows():
        recovery = row["recovery"]
        responses.append(
            DrawdownPeriodResponse(
                start=_date_to_string(row["start"]),
                trough=_date_to_string(row["trough"]),
                recovery=None if pd.isna(recovery) else _date_to_string(recovery),
                depth=_finite_float(row["depth"]),
                duration_days=int(row["duration_days"]),
                recovered=bool(row["recovered"]),
            )
        )
    return responses


def period_returns_to_responses(frame: pd.DataFrame) -> list[PeriodReturnResponse]:
    """Serialize worst-period return tables."""
    return [
        PeriodReturnResponse(
            period=str(row["period"]),
            value=_finite_float(row["return"]),
        )
        for _, row in frame.iterrows()
    ]


def stress_tests_to_responses(frame: pd.DataFrame) -> list[StressTestResponse]:
    """Serialize stress-test output rows."""
    return [
        StressTestResponse(
            scenario=str(row["scenario"]),
            description=str(row["description"]),
            portfolio_impact=_finite_float(row["portfolio_impact"]),
        )
        for _, row in frame.iterrows()
    ]


def exposure_to_responses(frame: pd.DataFrame) -> list[ExposureResponse]:
    """Serialize exposure aggregation rows."""
    return [
        ExposureResponse(
            group=str(row["group"]),
            weight=_finite_float(row["weight"]),
        )
        for _, row in frame.iterrows()
    ]


def concentration_to_responses(frame: pd.DataFrame) -> list[ConcentrationResponse]:
    """Serialize asset concentration rows."""
    return [
        ConcentrationResponse(
            asset=str(row["asset"]),
            weight=_finite_float(row["weight"]),
            cumulative_weight=_finite_float(row["cumulative_weight"]),
        )
        for _, row in frame.iterrows()
    ]


def serialize_strategy_comparison(
    comparison: StrategyComparisonResult,
    *,
    data_mode: DataMode,
    used_demo_data: bool,
    data_source: DataSourceMetadata,
) -> StrategyComparisonResponse:
    """Serialize a strategy comparison result for the public API."""
    return StrategyComparisonResponse(
        data_mode=data_mode,
        used_demo_data=used_demo_data,
        data_source=data_source_to_response(data_source),
        comparison=strategy_comparison_rows(comparison.comparison),
        runs=[
            StrategyRunResponse(
                strategy_type=run.strategy_type,
                name=run.name,
                portfolio_values=series_to_points(run.result.portfolio_values),
                drawdown=series_to_points(_drawdown_from_returns(run.result.returns)),
                metrics=MetricsResponse(
                    cagr=_finite_float(run.result.metrics.cagr),
                    annualized_volatility=_finite_float(
                        run.result.metrics.annualized_volatility
                    ),
                    max_drawdown=_finite_float(run.result.metrics.max_drawdown),
                    sharpe_ratio=_finite_float(run.result.metrics.sharpe_ratio),
                    sortino_ratio=_finite_float(run.result.metrics.sortino_ratio),
                    calmar_ratio=_finite_float(run.result.metrics.calmar_ratio),
                ),
                transactions=transactions_to_points(run.result.transactions),
            )
            for run in comparison.runs
        ],
    )


def strategy_comparison_rows(frame: pd.DataFrame) -> list[StrategyComparisonRow]:
    """Serialize the strategy comparison table."""
    return [
        StrategyComparisonRow(
            strategy=str(row["strategy"]),
            final_value=_finite_float(row["final_value"]),
            total_return=_finite_float(row["total_return"]),
            cagr=_finite_float(row["cagr"]),
            annualized_volatility=_finite_float(row["annualized_volatility"]),
            max_drawdown=_finite_float(row["max_drawdown"]),
            sharpe_ratio=_finite_float(row["sharpe_ratio"]),
            sortino_ratio=_finite_float(row["sortino_ratio"]),
            calmar_ratio=_finite_float(row["calmar_ratio"]),
            transaction_costs=_finite_float(row["transaction_costs"]),
        )
        for _, row in frame.iterrows()
    ]


def _drawdown_from_returns(returns: pd.Series) -> pd.Series:
    from ai_portfolio_lab.risk import calculate_drawdown_series

    return calculate_drawdown_series(returns)


def _date_to_string(value: object) -> str:
    return pd.Timestamp(str(value)).strftime("%Y-%m-%d")


def _finite_float(value: object) -> float:
    numeric = float(cast(float, value))
    if not math.isfinite(numeric):
        raise ValueError("API responses cannot contain non-finite numeric values.")
    return numeric
