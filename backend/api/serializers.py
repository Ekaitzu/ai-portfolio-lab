"""Serialization helpers for pandas-backed API responses."""

import math
from typing import cast

import pandas as pd

from ai_portfolio_lab.backtesting import BacktestResult
from ai_portfolio_lab.domain import (
    EXPOSURE_BY_ID,
    LISTING_BY_ID,
    LISTINGS_BY_INSTRUMENT_ID,
    ExposureDefinition,
    HistoricalSeriesDefinition,
    InstrumentDefinition,
    InstrumentResolution,
    MarketListing,
    get_historical_series,
)
from ai_portfolio_lab.engine_metadata import (
    CURRENCY_POLICY_VERSION,
    PRICE_POLICY_VERSION,
    YFINANCE_ADJUSTED_CLOSE_POLICY,
)
from ai_portfolio_lab.inflation import InflationAdjustment
from ai_portfolio_lab.risk import DrawdownPeriod
from ai_portfolio_lab.strategies import StrategyComparisonResult
from backend.api.schemas.backtest import (
    AnnualReturnPoint,
    BacktestResponse,
    MetricsResponse,
    RealReturnResponse,
    TimeSeriesPoint,
    TransactionPoint,
    WeightPoint,
)
from backend.api.schemas.common import (
    DataMode,
    DataSourceResponse,
    FxConversionResponse,
    HistoricalSeriesResponse,
    InflationMode,
    InflationProvenanceResponse,
    InstrumentInfoResponse,
    InstrumentListingResponse,
    InstrumentMappingResponse,
    ReportingCurrency,
)
from backend.api.schemas.common import (
    ExposureResponse as CatalogExposureResponse,
)
from backend.api.schemas.readiness import (
    DataReadinessRecord,
    DataReadinessResponse,
    ReadinessRecordType,
    ReadinessStatus,
)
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
from backend.api.services import DataSourceMetadata, ReadinessResult


def serialize_backtest_result(
    result: BacktestResult,
    *,
    data_mode: DataMode,
    used_demo_data: bool,
    data_source: DataSourceMetadata,
    inflation_adjustment: InflationAdjustment | None = None,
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
        real_returns=(
            None
            if inflation_adjustment is None
            else _real_returns_to_response(inflation_adjustment)
        ),
    )


def _real_returns_to_response(adjustment: InflationAdjustment) -> RealReturnResponse:
    return RealReturnResponse(
        real_final_account_value=_finite_float(adjustment.real_final_account_value),
        nominal_final_account_value=_finite_float(
            adjustment.nominal_account_value.iloc[-1]
        ),
        nominal_cagr=_finite_float(adjustment.nominal_cagr),
        real_cagr=_finite_float(adjustment.real_cagr),
        purchasing_power_reference_date=adjustment.purchasing_power_reference_date,
        fixed_annual_inflation_rate=adjustment.fixed_annual_inflation_rate,
        inflation_index=series_to_points(adjustment.inflation_index),
        nominal_performance_wealth_index=series_to_points(
            adjustment.nominal_performance_wealth_index
        ),
        real_performance_wealth_index=series_to_points(
            adjustment.real_performance_wealth_index
        ),
        real_account_values=series_to_points(adjustment.real_account_value),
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
        requested_instrument_ids=data_source.requested_instrument_ids,
        returned_instrument_ids=data_source.returned_instrument_ids,
        instrument_mappings=[
            instrument_mapping_to_response(mapping)
            for mapping in data_source.instrument_mappings
        ],
        reporting_currency=cast(ReportingCurrency, data_source.reporting_currency),
        native_currencies=data_source.native_currencies,
        fx_conversions=[
            FxConversionResponse(
                source_currency=item.source_currency,
                reporting_currency=item.reporting_currency,
                provider=item.provider,
                provider_symbol=item.provider_symbol,
                numerator_currency=item.numerator_currency,
                denominator_currency=item.denominator_currency,
                quote_convention=item.quote_convention,
                conversion_method=item.conversion_method,
                inversion_applied=item.inversion_applied,
                effective_start_date=item.effective_start_date,
                effective_end_date=item.effective_end_date,
                max_staleness_calendar_days=item.max_staleness_calendar_days,
                currency_policy_version=item.currency_policy_version,
            )
            for item in data_source.fx_conversions
        ],
        currency_policy_version=CURRENCY_POLICY_VERSION,
        inflation=InflationProvenanceResponse(
            inflation_mode=cast(InflationMode, data_source.inflation.inflation_mode),
            fixed_annual_inflation_rate=(
                data_source.inflation.fixed_annual_inflation_rate
            ),
            inflation_policy_version=data_source.inflation.inflation_policy_version,
            purchasing_power_reference_date=(
                data_source.inflation.purchasing_power_reference_date
            ),
        ),
        requested_start_date=data_source.requested_start_date,
        requested_end_date=data_source.requested_end_date,
        actual_start_date=data_source.actual_start_date,
        actual_end_date=data_source.actual_end_date,
        effective_start_date=data_source.effective_start_date,
        effective_end_date=data_source.effective_end_date,
        price_series_semantics=data_source.price_series_semantics,
        price_policy_version=data_source.price_policy_version,
        price_field=data_source.price_field,
        adjustment_basis=data_source.adjustment_basis,
        distributions_adjusted=data_source.distributions_adjusted,
        splits_adjusted=data_source.splits_adjusted,
        series_kind=data_source.series_kind,
        financial_engine_version=data_source.financial_engine_version,
        formula_spec_version=data_source.formula_spec_version,
        validation_policy=data_source.validation_policy,
        alignment_policy=data_source.alignment_policy,
        warnings=data_source.warnings,
    )


def readiness_to_response(result: ReadinessResult) -> DataReadinessResponse:
    """Serialize market-data readiness diagnostics."""
    return DataReadinessResponse(
        ready=result.ready,
        status=result.status,
        requested_start_date=result.requested_start_date,
        requested_end_date=result.requested_end_date,
        effective_start_date=result.effective_start_date,
        effective_end_date=result.effective_end_date,
        limiting_instrument_id=result.limiting_instrument_id,
        warnings=result.warnings,
        records=[
            DataReadinessRecord(
                record_type=cast(ReadinessRecordType, record.record_type),
                instrument_id=record.instrument_id,
                display_name=record.display_name,
                provider=record.provider,
                provider_symbol=record.provider_symbol,
                listing_id=record.listing_id,
                cache_status=record.cache_status,
                cache_freshness=record.cache_freshness,
                requested_start_date=record.requested_start_date,
                requested_end_date=record.requested_end_date,
                available_start_date=record.available_start_date,
                available_end_date=record.available_end_date,
                effective_start_date=record.effective_start_date,
                effective_end_date=record.effective_end_date,
                earliest_observation=record.earliest_observation,
                latest_observation=record.latest_observation,
                observation_count=record.observation_count,
                currency=record.currency,
                series_type=record.series_type,
                adjustment_basis=record.adjustment_basis,
                source_currency=record.source_currency,
                reporting_currency=record.reporting_currency,
                fx_pair_identity=record.fx_pair_identity,
                quote_convention=record.quote_convention,
                conversion_method=record.conversion_method,
                inversion_applied=record.inversion_applied,
                max_staleness_calendar_days=record.max_staleness_calendar_days,
                readiness_status=cast(ReadinessStatus, record.readiness_status),
                validation_message=record.validation_message,
                retryable=record.retryable,
                recovery_action=record.recovery_action,
            )
            for record in result.records
        ],
    )


def instrument_to_response(
    instrument: InstrumentDefinition,
) -> InstrumentInfoResponse:
    """Serialize a catalog instrument for public API responses."""
    exposure = EXPOSURE_BY_ID[instrument.exposure_id]
    series = get_historical_series(instrument.id)
    return InstrumentInfoResponse(
        id=instrument.id,
        exposure_id=instrument.exposure_id,
        legal_name=instrument.legal_name,
        short_name=instrument.short_name,
        isin=instrument.isin,
        vehicle_type=instrument.vehicle_type,
        provider_name=instrument.provider_name,
        domicile=instrument.domicile,
        ucits=instrument.ucits,
        base_currency=instrument.base_currency,
        share_class_currency=instrument.share_class_currency,
        income_policy=instrument.income_policy,
        replication_method=instrument.replication_method,
        currency_hedged=instrument.currency_hedged,
        ongoing_cost_percent=instrument.ongoing_cost_percent,
        inception_date=_date_or_none(instrument.inception_date),
        official_product_url=instrument.official_product_url,
        metadata_verified_at=_date_or_none(instrument.metadata_verified_at),
        verification_status=instrument.verification_status,
        is_core_instrument=instrument.is_core_instrument,
        core_classification=instrument.core_classification,
        available_for_portfolio=instrument.available_for_portfolio,
        available_as_benchmark=instrument.available_as_benchmark,
        available_as_defensive_asset=instrument.available_as_defensive_asset,
        exposure=exposure_to_catalog_response(exposure),
        listings=[
            listing_to_response(listing)
            for listing in LISTINGS_BY_INSTRUMENT_ID[instrument.id]
        ],
        historical_series=historical_series_to_response(series),
    )


def exposure_to_catalog_response(
    exposure: ExposureDefinition,
) -> CatalogExposureResponse:
    """Serialize catalog exposure metadata."""
    return CatalogExposureResponse(
        id=exposure.id,
        display_name=exposure.display_name,
        short_description=exposure.short_description,
        asset_class=exposure.asset_class,
        subcategory=exposure.subcategory,
        geographic_scope=exposure.geographic_scope,
        index_name=exposure.index_name,
        is_core_exposure=exposure.is_core_exposure,
    )


def listing_to_response(listing: MarketListing) -> InstrumentListingResponse:
    """Serialize listing metadata."""
    return InstrumentListingResponse(
        id=listing.id,
        exchange_name=listing.exchange_name,
        exchange_code=listing.exchange_code,
        ticker=listing.ticker,
        trading_currency=listing.trading_currency,
        data_provider=listing.data_provider,
        data_provider_symbol=listing.data_provider_symbol,
        is_preferred_data_listing=listing.is_preferred_data_listing,
        listing_verified_at=_date_or_none(listing.listing_verified_at),
        verification_status=listing.verification_status,
        source_note=listing.source_note,
    )


def historical_series_to_response(
    series: HistoricalSeriesDefinition,
) -> HistoricalSeriesResponse:
    """Serialize historical-series metadata."""
    return HistoricalSeriesResponse(
        series_type=series.series_type,
        data_provider=series.data_provider,
        provider_symbol=series.provider_symbol,
        exact_instrument_history=series.exact_instrument_history,
        proxy_explanation=series.proxy_explanation,
        available_for_simulation=series.available_for_simulation,
        price_basis=series.price_basis,
        verified_at=_date_or_none(series.verified_at),
        verification_status=series.verification_status,
        verification_method=series.verification_method,
    )


def instrument_mapping_to_response(
    mapping: InstrumentResolution,
) -> InstrumentMappingResponse:
    """Serialize provider mapping used by instrument-mode analytics."""
    listing = LISTING_BY_ID.get(mapping.listing_id or "")
    series = get_historical_series(mapping.instrument_id)
    return InstrumentMappingResponse(
        instrument_id=mapping.instrument_id,
        listing_id=mapping.listing_id,
        provider=mapping.provider,
        provider_symbol=mapping.provider_symbol,
        currency=None if listing is None else listing.trading_currency,
        series_type=mapping.series_type,
        price_series_semantics="adjusted_close_real_market_observations",
        price_policy_version=PRICE_POLICY_VERSION,
        price_field=YFINANCE_ADJUSTED_CLOSE_POLICY.price_field,
        adjustment_basis=series.price_basis,
        distributions_adjusted=YFINANCE_ADJUSTED_CLOSE_POLICY.distributions_adjusted,
        splits_adjusted=YFINANCE_ADJUSTED_CLOSE_POLICY.splits_adjusted,
        series_kind=YFINANCE_ADJUSTED_CLOSE_POLICY.series_kind,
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
        decline_duration_days=period.decline_duration_days,
        decline_duration_observations=period.decline_duration_observations,
        recovery_duration_days=period.recovery_duration_days,
        recovery_duration_observations=period.recovery_duration_observations,
        total_underwater_days=period.total_underwater_days,
        total_underwater_observations=period.total_underwater_observations,
        ongoing=period.ongoing,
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
                decline_duration_days=int(row["decline_duration_days"]),
                decline_duration_observations=int(row["decline_duration_observations"]),
                recovery_duration_days=(
                    None
                    if pd.isna(row["recovery_duration_days"])
                    else int(row["recovery_duration_days"])
                ),
                recovery_duration_observations=(
                    None
                    if pd.isna(row["recovery_duration_observations"])
                    else int(row["recovery_duration_observations"])
                ),
                total_underwater_days=int(row["total_underwater_days"]),
                total_underwater_observations=int(row["total_underwater_observations"]),
                ongoing=bool(row["ongoing"]),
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


def _date_or_none(value: object | None) -> str | None:
    return None if value is None else _date_to_string(value)


def _finite_float(value: object) -> float:
    numeric = float(cast(float, value))
    if not math.isfinite(numeric):
        raise ValueError("API responses cannot contain non-finite numeric values.")
    return numeric
