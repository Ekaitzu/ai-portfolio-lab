"""Shared backend service helpers for API routes."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pandas as pd

from ai_portfolio_lab.backtesting import BacktestConfig, BacktestResult, run_backtest
from ai_portfolio_lab.currency import (
    CURRENCY_POLICY_VERSION,
    MAX_FX_STALENESS_CALENDAR_DAYS,
    FxAlignment,
    FxConversionPlan,
    FxCoverageError,
    FxPairDefinition,
    UnsupportedCurrencyConversionError,
    align_fx_rates,
    resolve_fx_conversion,
)
from ai_portfolio_lab.data.cache import (
    CACHE_FORMAT_VERSION,
    CacheMetadata,
    CacheSeriesMetadata,
    build_cache_key,
    cache_exists,
    get_cache_dir,
    load_cache_metadata,
    load_price_frame,
    resolve_cache_root,
    save_price_frame_with_metadata,
)
from ai_portfolio_lab.data.cleaning import (
    DataValidationError,
    align_price_frame,
)
from ai_portfolio_lab.data.loaders import (
    AdjustedPriceUnavailableError,
    download_fx_history,
    download_price_history,
)
from ai_portfolio_lab.domain import (
    DEFAULT_ASSET_CATALOG,
    INSTRUMENT_BY_ID,
    LEGACY_SYMBOL_TO_INSTRUMENT_ID,
    InstrumentResolution,
    get_historical_series,
    get_preferred_listing,
    resolve_instrument_for_simulation,
)
from ai_portfolio_lab.engine_metadata import (
    FINANCIAL_ENGINE_VERSION,
    FORMULA_SPEC_VERSION,
    INFLATION_POLICY_VERSION,
    PRICE_POLICY_VERSION,
    YFINANCE_ADJUSTED_CLOSE_POLICY,
    YFINANCE_FX_CLOSE_POLICY,
)
from ai_portfolio_lab.inflation import (
    InflationAdjustment,
    calculate_fixed_inflation_adjustment,
)
from backend.api.errors import (
    AdjustedPriceUnavailableApiError,
    ApiDomainError,
    CacheCorruptError,
    CacheMetadataMismatchError,
    CacheUnavailableError,
    EndCoverageUnavailableError,
    ExternalDataError,
    FxCoverageInsufficientApiError,
    FxCurrencyMismatchApiError,
    FxRateUnavailableApiError,
    HistoricalCoverageError,
    IncompatiblePriceBasisError,
    InstrumentHistoryUnavailableError,
    InsufficientObservationsError,
    InvalidAuxiliaryInstrumentError,
    InvalidExactSeriesError,
    InvalidInstrumentWeightsError,
    MixedIdentifierModesError,
    NoCommonEffectiveRangeError,
    ProviderDataUnusableError,
    ProviderRateLimitError,
    ProviderTemporaryFailureError,
    ProviderTimeoutError,
    StartCoverageUnavailableError,
    UnknownInstrumentError,
    UnsupportedCalendarMappingError,
    UnsupportedCurrencyConversionApiError,
)
from backend.api.schemas.backtest import BacktestRequest
from backend.api.schemas.common import ActualDataSource, DataMode

DATA_PROVIDER = "yfinance"
DATA_INTERVAL = "1d"
FX_PROVIDER = "yfinance"
FX_INTERVAL = "1d"
RECENT_CACHE_TTL = timedelta(hours=24)
HISTORICAL_RANGE_GRACE = timedelta(days=7)
RAW_PRICE_SERIES_SEMANTICS = "adjusted_close_real_market_observations"
PROCESSED_PRICE_SERIES_SEMANTICS = "portfolio_aligned_adjusted_close"
PRICE_FIELD = YFINANCE_ADJUSTED_CLOSE_POLICY.price_field
ADJUSTMENT_BASIS = YFINANCE_ADJUSTED_CLOSE_POLICY.adjustment_basis
SERIES_KIND = YFINANCE_ADJUSTED_CLOSE_POLICY.series_kind
PRICE_POLICY_DESCRIPTION = YFINANCE_ADJUSTED_CLOSE_POLICY.description
FX_PRICE_SERIES_SEMANTICS = "raw_fx_close_real_market_observations"
FX_PRICE_FIELD = YFINANCE_FX_CLOSE_POLICY.price_field
FX_ADJUSTMENT_BASIS = YFINANCE_FX_CLOSE_POLICY.adjustment_basis
FX_SERIES_KIND = YFINANCE_FX_CLOSE_POLICY.series_kind
VALIDATION_POLICY = "real_market_data_v1"
ALIGNMENT_POLICY = "forward_fill_after_first_real_observation_on_union_dates"
EXCHANGE_BOUNDARY_TOLERANCE = timedelta(days=7)
CRYPTO_BOUNDARY_TOLERANCE = timedelta(days=1)
EXCHANGE_INTERNAL_GAP_LIMIT = timedelta(days=10)
CRYPTO_INTERNAL_GAP_LIMIT = timedelta(days=2)
MIN_EFFECTIVE_OBSERVATIONS = 2
PROVIDER_MAX_ATTEMPTS = 3
PROVIDER_BACKOFF_SECONDS = 0.05

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class DataSourceMetadata:
    """Internal representation of public data-source metadata."""

    requested_mode: DataMode
    actual_source: ActualDataSource
    provider: str | None
    cache_hit: bool
    retrieved_at: str
    requested_symbols: list[str]
    returned_symbols: list[str]
    requested_start_date: str
    requested_end_date: str
    actual_start_date: str | None
    actual_end_date: str | None
    effective_start_date: str | None
    effective_end_date: str | None
    price_series_semantics: str
    price_policy_version: str
    price_field: str
    adjustment_basis: str
    distributions_adjusted: bool
    splits_adjusted: bool
    series_kind: str
    financial_engine_version: str
    formula_spec_version: str
    validation_policy: str
    alignment_policy: str | None
    warnings: list[str]
    requested_instrument_ids: list[str]
    returned_instrument_ids: list[str]
    instrument_mappings: list[InstrumentResolution]
    reporting_currency: str
    native_currencies: dict[str, str]
    fx_conversions: list[FxConversionMetadata]
    inflation: InflationMetadata


@dataclass(frozen=True)
class FxConversionMetadata:
    """Request-level FX conversion provenance."""

    source_currency: str
    reporting_currency: str
    provider: str | None
    provider_symbol: str | None
    numerator_currency: str | None
    denominator_currency: str | None
    quote_convention: str | None
    conversion_method: str
    inversion_applied: bool
    effective_start_date: str | None
    effective_end_date: str | None
    max_staleness_calendar_days: int
    currency_policy_version: str


@dataclass(frozen=True)
class InflationMetadata:
    """Inflation policy provenance for one analytics request."""

    inflation_mode: str
    fixed_annual_inflation_rate: float | None
    inflation_policy_version: str
    purchasing_power_reference_date: str | None


@dataclass(frozen=True)
class PriceDataContext:
    """Loaded prices plus provenance metadata."""

    prices: pd.DataFrame
    data_source: DataSourceMetadata
    coverage: CoverageReport


@dataclass(frozen=True)
class ResolvedIdentifiers:
    """Identifier-mode resolution for one analytics request."""

    mode: str
    requested_ids: list[str]
    provider_symbols: list[str]
    provider_to_result: dict[str, str]
    instrument_mappings: list[InstrumentResolution]
    benchmark_id: str | None


@dataclass(frozen=True)
class CachedPriceFrame:
    """A cached price frame and its persistent metadata."""

    prices: pd.DataFrame
    metadata: CacheMetadata
    coverage: CoverageReport


@dataclass(frozen=True)
class SeriesCoverage:
    """Coverage diagnostics for one exact provider series."""

    requested_id: str
    provider_symbol: str
    display_name: str
    provider: str
    listing_id: str | None
    series_type: str
    currency: str | None
    adjustment_basis: str
    requested_start_date: str
    requested_end_date: str
    available_start_date: str | None
    available_end_date: str | None
    effective_start_date: str | None
    effective_end_date: str | None
    observation_count: int
    boundary_tolerance_days: int
    internal_gap_limit_days: int


@dataclass(frozen=True)
class CoverageReport:
    """Portfolio-level effective coverage report."""

    effective_start_date: str
    effective_end_date: str
    series: list[SeriesCoverage]


@dataclass(frozen=True)
class ReadinessRecord:
    """Readiness status for one required market-data series."""

    instrument_id: str
    display_name: str
    provider: str | None
    provider_symbol: str | None
    listing_id: str | None
    cache_status: str
    cache_freshness: str
    requested_start_date: str
    requested_end_date: str
    available_start_date: str | None
    available_end_date: str | None
    effective_start_date: str | None
    effective_end_date: str | None
    earliest_observation: str | None
    latest_observation: str | None
    observation_count: int
    currency: str | None
    series_type: str | None
    adjustment_basis: str
    readiness_status: str
    validation_message: str
    retryable: bool
    recovery_action: str | None
    record_type: str = "instrument_price"
    source_currency: str | None = None
    reporting_currency: str | None = None
    fx_pair_identity: str | None = None
    quote_convention: str | None = None
    conversion_method: str | None = None
    inversion_applied: bool | None = None
    max_staleness_calendar_days: int | None = None


@dataclass(frozen=True)
class ReadinessResult:
    """Readiness summary for a portfolio data request."""

    ready: bool
    status: str
    requested_start_date: str
    requested_end_date: str
    effective_start_date: str | None
    effective_end_date: str | None
    limiting_instrument_id: str | None
    records: list[ReadinessRecord]
    warnings: list[str]


@dataclass(frozen=True)
class SimulationContext:
    """Prepared inputs and result for endpoints built on a portfolio backtest."""

    prices: pd.DataFrame
    config: BacktestConfig
    result: BacktestResult
    used_demo_data: bool
    data_source: DataSourceMetadata
    inflation_adjustment: InflationAdjustment


@dataclass(frozen=True)
class FxLoadResult:
    """Loaded FX rates and provenance."""

    rates: pd.Series
    metadata: CacheMetadata
    actual_source: ActualDataSource
    cache_hit: bool
    warnings: list[str]


def load_price_data_for_request(request: BacktestRequest) -> PriceDataContext:
    """Load cleaned prices and provenance for an API request."""
    identifiers = resolve_request_identifiers(request)
    native_context = _load_native_live_or_cached_prices(request, identifiers)
    return _convert_context_to_reporting_currency(request, identifiers, native_context)


def load_prices_for_request(request: BacktestRequest) -> pd.DataFrame:
    """Load cleaned prices for callers that only need the DataFrame."""
    return load_price_data_for_request(request).prices


def build_backtest_config(request: BacktestRequest) -> BacktestConfig:
    """Build an engine config from validated API request fields."""
    identifiers = resolve_request_identifiers(request)
    return BacktestConfig(
        initial_capital=request.initial_capital,
        target_weights=request.weights,
        rebalance_frequency=request.rebalance_frequency,
        monthly_contribution=request.monthly_contribution,
        monthly_withdrawal=request.monthly_withdrawal,
        transaction_cost_rate=request.transaction_cost_rate,
        benchmark_symbol=identifiers.benchmark_id,
    )


def prepare_simulation(request: BacktestRequest) -> SimulationContext:
    """Load prices and run the existing backtesting engine."""
    price_context = load_price_data_for_request(request)
    config = build_backtest_config(request)
    result = run_backtest(price_context.prices, config)
    inflation_adjustment = calculate_fixed_inflation_adjustment(
        portfolio_values=result.portfolio_values,
        returns=result.returns,
        nominal_cagr=result.metrics.cagr,
        inflation_mode=request.inflation_mode,
        fixed_annual_inflation_rate=request.fixed_annual_inflation_rate,
    )
    return SimulationContext(
        prices=price_context.prices,
        config=config,
        result=result,
        used_demo_data=False,
        data_source=price_context.data_source,
        inflation_adjustment=inflation_adjustment,
    )


def check_data_readiness(request: object) -> ReadinessResult:
    """Return portfolio market-data readiness without running analytics."""
    if not isinstance(request, BacktestRequest):
        raise TypeError("Readiness requests must extend BacktestRequest.")
    identifiers = _resolve_readiness_identifiers(request)
    cache_root = resolve_cache_root()
    raw_path, processed_path = _cache_paths(
        identifiers.provider_symbols,
        start=request.start_date,
        end=request.end_date,
        cache_root=cache_root,
    )
    warnings: list[str] = []
    fetch_policy = str(getattr(request, "fetch_policy", "check_only"))

    try:
        processed_cache = _try_load_cached_prices(
            processed_path,
            identifiers.provider_symbols,
            request,
            description="processed",
            warnings=warnings,
        )
        if processed_cache is not None and _cache_is_usable_for_mode(
            processed_cache.metadata,
            request,
            warnings=warnings,
            description="processed",
        ):
            return _readiness_from_coverage(
                request,
                identifiers,
                processed_cache.coverage,
                status="ready_cached",
                cache_status="processed_cache_hit",
                cache_freshness=_cache_freshness_label(
                    processed_cache.metadata,
                    request,
                ),
                warnings=warnings,
                retrieved_at=processed_cache.metadata.retrieved_at,
                ready=True,
            )

        raw_cache = _try_load_cached_prices(
            raw_path,
            identifiers.provider_symbols,
            request,
            description="raw",
            warnings=warnings,
        )
        if raw_cache is not None and _cache_is_usable_for_mode(
            raw_cache.metadata,
            request,
            warnings=warnings,
            description="raw",
        ):
            return _readiness_from_coverage(
                request,
                identifiers,
                raw_cache.coverage,
                status="ready_cached",
                cache_status="raw_cache_hit",
                cache_freshness=_cache_freshness_label(raw_cache.metadata, request),
                warnings=warnings,
                retrieved_at=raw_cache.metadata.retrieved_at,
                ready=True,
            )
    except CacheCorruptError as exc:
        return _readiness_from_error(
            request,
            identifiers,
            exc,
            readiness_status="cache_rejected",
            cache_status="cache_rejected",
            warnings=warnings,
        )

    if request.data_mode == "cache_only":
        return _readiness_without_cache(
            request,
            identifiers,
            status="cache_only_miss",
            cache_status="cache_miss",
            message="No verified saved market data covers this request.",
            recovery_action="Use automatic real market data or change the date range.",
            warnings=warnings,
        )

    if fetch_policy == "check_only":
        return _readiness_without_cache(
            request,
            identifiers,
            status="fetch_required",
            cache_status="cache_miss_or_stale",
            message="Real market data must be fetched before simulation.",
            recovery_action="Fetch real market data.",
            warnings=warnings,
        )

    try:
        context = _load_native_live_or_cached_prices(request, identifiers)
    except CacheCorruptError as exc:
        return _readiness_from_error(
            request,
            identifiers,
            exc,
            readiness_status="cache_rejected",
            cache_status="cache_rejected",
            warnings=warnings,
        )
    except HistoricalCoverageError as exc:
        return _readiness_from_error(
            request,
            identifiers,
            exc,
            readiness_status="insufficient_coverage",
            cache_status="not_ready",
            warnings=warnings,
        )
    except ProviderDataUnusableError as exc:
        return _readiness_from_error(
            request,
            identifiers,
            exc,
            readiness_status="invalid_series",
            cache_status="not_ready",
            warnings=warnings,
        )
    except ExternalDataError as exc:
        return _readiness_from_error(
            request,
            identifiers,
            exc,
            readiness_status="provider_unavailable",
            cache_status="not_ready",
            warnings=warnings,
        )

    return _readiness_from_coverage(
        request,
        identifiers,
        context.coverage,
        status="ready_cached" if context.data_source.cache_hit else "ready_fetched",
        cache_status="cache_hit" if context.data_source.cache_hit else "provider_fetch",
        cache_freshness="fresh" if not context.data_source.cache_hit else "valid",
        warnings=[*warnings, *context.data_source.warnings],
        retrieved_at=context.data_source.retrieved_at,
        ready=True,
    )


def _readiness_from_coverage(
    request: BacktestRequest,
    identifiers: ResolvedIdentifiers,
    coverage: CoverageReport,
    *,
    status: str,
    cache_status: str,
    cache_freshness: str,
    warnings: list[str],
    retrieved_at: str | None,
    ready: bool,
) -> ReadinessResult:
    records = [
        ReadinessRecord(
            record_type=(
                "benchmark_price"
                if identifiers.benchmark_id is not None
                and series.requested_id == identifiers.benchmark_id
                else "instrument_price"
            ),
            instrument_id=series.requested_id,
            display_name=series.display_name,
            provider=series.provider,
            provider_symbol=series.provider_symbol,
            listing_id=series.listing_id,
            cache_status=cache_status,
            cache_freshness=cache_freshness,
            requested_start_date=series.requested_start_date,
            requested_end_date=series.requested_end_date,
            available_start_date=series.available_start_date,
            available_end_date=series.available_end_date,
            effective_start_date=series.effective_start_date,
            effective_end_date=series.effective_end_date,
            earliest_observation=series.available_start_date,
            latest_observation=series.available_end_date,
            observation_count=series.observation_count,
            currency=series.currency,
            series_type=series.series_type,
            adjustment_basis=series.adjustment_basis,
            readiness_status=status,
            validation_message=_readiness_success_message(status, retrieved_at),
            retryable=False,
            recovery_action=None,
        )
        for series in coverage.series
    ]
    fx_records, fx_ready, fx_warnings = _fx_readiness_records(
        request,
        identifiers,
        coverage,
        fetch_policy=str(getattr(request, "fetch_policy", "check_only")),
    )
    records.extend(fx_records)
    warnings = [*warnings, *fx_warnings]
    final_ready = ready and fx_ready
    return ReadinessResult(
        ready=final_ready,
        status="ready" if final_ready else "fetch_required",
        requested_start_date=str(request.start_date),
        requested_end_date=str(request.end_date),
        effective_start_date=coverage.effective_start_date,
        effective_end_date=coverage.effective_end_date,
        limiting_instrument_id=None,
        records=records,
        warnings=warnings,
    )


def _fx_readiness_records(
    request: BacktestRequest,
    identifiers: ResolvedIdentifiers,
    coverage: CoverageReport,
    *,
    fetch_policy: str,
) -> tuple[list[ReadinessRecord], bool, list[str]]:
    reporting_currency = _resolve_reporting_currency(request, identifiers)
    currencies = sorted(
        {series.currency for series in coverage.series if series.currency}
    )
    records: list[ReadinessRecord] = []
    warnings: list[str] = []
    all_ready = True
    valuation_dates = pd.date_range(
        start=coverage.effective_start_date,
        end=coverage.effective_end_date,
        freq="D",
    )
    for currency in currencies:
        try:
            plan = resolve_fx_conversion(currency, reporting_currency)
        except UnsupportedCurrencyConversionError as exc:
            records.append(
                _fx_readiness_error_record(
                    source_currency=currency,
                    reporting_currency=reporting_currency,
                    status="invalid_series",
                    message=str(exc),
                    retryable=False,
                    recovery_action="Choose another reporting currency.",
                )
            )
            all_ready = False
            continue
        if plan.use == "identity":
            continue
        try:
            if fetch_policy == "check_only":
                result = _try_read_fx_for_readiness(request, plan, valuation_dates)
                if result is None:
                    records.append(
                        _fx_readiness_error_record(
                            source_currency=currency,
                            reporting_currency=reporting_currency,
                            status="fetch_required",
                            message="FX data must be fetched before simulation.",
                            retryable=request.data_mode != "cache_only",
                            recovery_action="Fetch real market data.",
                            plan=plan,
                        )
                    )
                    all_ready = False
                    continue
            else:
                result = _load_fx_for_plan(
                    request,
                    plan,
                    valuation_dates=valuation_dates,
                )
            alignment = align_fx_rates(result.rates, valuation_dates, plan)
            records.append(
                _fx_readiness_success_record(
                    plan,
                    result,
                    alignment,
                    status="ready_cached" if result.cache_hit else "ready_fetched",
                )
            )
            warnings.extend(result.warnings)
        except (FxCoverageError, ApiDomainError) as exc:
            records.append(
                _fx_readiness_error_record(
                    source_currency=currency,
                    reporting_currency=reporting_currency,
                    status="cache_only_miss"
                    if request.data_mode == "cache_only"
                    else "invalid_series",
                    message=str(exc),
                    retryable=getattr(exc, "retryable", False),
                    recovery_action=getattr(exc, "recovery_action", None),
                    plan=plan,
                )
            )
            all_ready = False
    return records, all_ready, warnings


def _try_read_fx_for_readiness(
    request: BacktestRequest,
    plan: FxConversionPlan,
    valuation_dates: pd.DatetimeIndex,
) -> FxLoadResult | None:
    if plan.pair is None:
        return None
    fx_start = pd.Timestamp(valuation_dates[0]) - pd.Timedelta(
        days=MAX_FX_STALENESS_CALENDAR_DAYS
    )
    fx_end = pd.Timestamp(valuation_dates[-1])
    path = _fx_cache_path(
        plan.pair,
        start=fx_start,
        end=fx_end,
        cache_root=resolve_cache_root(),
    )
    cached = _try_load_fx_cache(path, plan.pair, request, start=fx_start, end=fx_end)
    if cached is None:
        return None
    if not _cache_is_usable_for_mode(
        cached.metadata,
        request,
        warnings=[],
        description="fx",
    ):
        return None
    return FxLoadResult(
        rates=cached.prices[plan.pair.provider_symbol],
        metadata=cached.metadata,
        actual_source="cache",
        cache_hit=True,
        warnings=[],
    )


def _fx_readiness_success_record(
    plan: FxConversionPlan,
    result: FxLoadResult,
    alignment: FxAlignment,
    *,
    status: str,
) -> ReadinessRecord:
    pair = plan.pair
    provider_symbol = None if pair is None else pair.provider_symbol
    return ReadinessRecord(
        record_type="fx_rate",
        instrument_id=f"fx:{plan.source_currency}->{plan.reporting_currency}",
        display_name=f"{plan.source_currency} to {plan.reporting_currency} FX",
        provider=None if pair is None else pair.provider,
        provider_symbol=provider_symbol,
        listing_id=None,
        cache_status="cache_hit" if result.cache_hit else "provider_fetch",
        cache_freshness="valid" if result.cache_hit else "fresh",
        requested_start_date=result.metadata.requested_start_date,
        requested_end_date=result.metadata.requested_end_date,
        available_start_date=result.metadata.actual_start_date,
        available_end_date=result.metadata.actual_end_date,
        effective_start_date=alignment.effective_start_date,
        effective_end_date=alignment.effective_end_date,
        earliest_observation=result.metadata.actual_start_date,
        latest_observation=result.metadata.actual_end_date,
        observation_count=result.metadata.series[0].observation_count,
        currency=plan.reporting_currency,
        series_type=FX_SERIES_KIND,
        adjustment_basis=FX_ADJUSTMENT_BASIS,
        readiness_status=status,
        validation_message=(
            "Ready - verified FX data supports the selected reporting currency."
        ),
        retryable=False,
        recovery_action=None,
        source_currency=plan.source_currency,
        reporting_currency=plan.reporting_currency,
        fx_pair_identity=provider_symbol,
        quote_convention=None if pair is None else pair.quote_convention,
        conversion_method=plan.use,
        inversion_applied=plan.inversion_applied,
        max_staleness_calendar_days=alignment.max_staleness_calendar_days,
    )


def _fx_readiness_error_record(
    *,
    source_currency: str,
    reporting_currency: str,
    status: str,
    message: str,
    retryable: bool,
    recovery_action: str | None,
    plan: FxConversionPlan | None = None,
) -> ReadinessRecord:
    pair = None if plan is None else plan.pair
    return ReadinessRecord(
        record_type="fx_rate",
        instrument_id=f"fx:{source_currency}->{reporting_currency}",
        display_name=f"{source_currency} to {reporting_currency} FX",
        provider=None if pair is None else pair.provider,
        provider_symbol=None if pair is None else pair.provider_symbol,
        listing_id=None,
        cache_status="not_ready",
        cache_freshness="unknown",
        requested_start_date="",
        requested_end_date="",
        available_start_date=None,
        available_end_date=None,
        effective_start_date=None,
        effective_end_date=None,
        earliest_observation=None,
        latest_observation=None,
        observation_count=0,
        currency=reporting_currency,
        series_type=FX_SERIES_KIND,
        adjustment_basis=FX_ADJUSTMENT_BASIS,
        readiness_status=status,
        validation_message=message,
        retryable=retryable,
        recovery_action=recovery_action,
        source_currency=source_currency,
        reporting_currency=reporting_currency,
        fx_pair_identity=None if pair is None else pair.provider_symbol,
        quote_convention=None if pair is None else pair.quote_convention,
        conversion_method=None if plan is None else plan.use,
        inversion_applied=None if plan is None else plan.inversion_applied,
        max_staleness_calendar_days=MAX_FX_STALENESS_CALENDAR_DAYS,
    )


def _readiness_without_cache(
    request: BacktestRequest,
    identifiers: ResolvedIdentifiers,
    *,
    status: str,
    cache_status: str,
    message: str,
    recovery_action: str,
    warnings: list[str],
) -> ReadinessResult:
    records = [
        _empty_readiness_record(
            request,
            provider_symbol,
            identifiers,
            readiness_status=status,
            cache_status=cache_status,
            validation_message=message,
            retryable=request.data_mode != "cache_only",
            recovery_action=recovery_action,
        )
        for provider_symbol in identifiers.provider_symbols
    ]
    return ReadinessResult(
        ready=False,
        status=status,
        requested_start_date=str(request.start_date),
        requested_end_date=str(request.end_date),
        effective_start_date=None,
        effective_end_date=None,
        limiting_instrument_id=records[0].instrument_id if records else None,
        records=records,
        warnings=warnings,
    )


def _readiness_from_error(
    request: BacktestRequest,
    identifiers: ResolvedIdentifiers,
    exc: Exception,
    *,
    readiness_status: str,
    cache_status: str,
    warnings: list[str],
) -> ReadinessResult:
    instrument_id = (
        exc.instrument_id
        if isinstance(exc, HistoricalCoverageError) and exc.instrument_id is not None
        else identifiers.requested_ids[0]
    )
    records = [
        _empty_readiness_record(
            request,
            provider_symbol,
            identifiers,
            readiness_status=(
                readiness_status
                if _result_id_for_provider_symbol(provider_symbol, identifiers)
                == instrument_id
                else "fetch_required"
            ),
            cache_status=cache_status,
            validation_message=str(exc),
            retryable=getattr(exc, "retryable", False),
            recovery_action=getattr(exc, "recovery_action", None),
            exc=exc if isinstance(exc, HistoricalCoverageError) else None,
        )
        for provider_symbol in identifiers.provider_symbols
    ]
    return ReadinessResult(
        ready=False,
        status=readiness_status,
        requested_start_date=str(request.start_date),
        requested_end_date=str(request.end_date),
        effective_start_date=getattr(exc, "effective_start_date", None),
        effective_end_date=getattr(exc, "effective_end_date", None),
        limiting_instrument_id=instrument_id,
        records=records,
        warnings=warnings,
    )


def _empty_readiness_record(
    request: BacktestRequest,
    provider_symbol: str,
    identifiers: ResolvedIdentifiers,
    *,
    readiness_status: str,
    cache_status: str,
    validation_message: str,
    retryable: bool,
    recovery_action: str | None,
    exc: HistoricalCoverageError | None = None,
) -> ReadinessRecord:
    identity = _cache_identity_for_symbol(provider_symbol, identifiers)
    result_id = _result_id_for_provider_symbol(provider_symbol, identifiers)
    return ReadinessRecord(
        instrument_id=result_id,
        display_name=_display_name_for_identity(identity, result_id),
        provider=identity.provider,
        provider_symbol=provider_symbol,
        listing_id=identity.listing_id,
        cache_status=cache_status,
        cache_freshness="unknown",
        requested_start_date=str(request.start_date),
        requested_end_date=str(request.end_date),
        available_start_date=getattr(exc, "available_start_date", None),
        available_end_date=getattr(exc, "available_end_date", None),
        effective_start_date=getattr(exc, "effective_start_date", None),
        effective_end_date=getattr(exc, "effective_end_date", None),
        earliest_observation=getattr(exc, "available_start_date", None),
        latest_observation=getattr(exc, "available_end_date", None),
        observation_count=0,
        currency=identity.currency,
        series_type=identity.series_type,
        adjustment_basis=ADJUSTMENT_BASIS,
        readiness_status=readiness_status,
        validation_message=validation_message,
        retryable=retryable,
        recovery_action=recovery_action,
    )


def _readiness_success_message(status: str, retrieved_at: str | None) -> str:
    if status == "ready_cached":
        return f"Ready - verified saved data retrieved at {retrieved_at}."
    if status == "ready_fetched":
        return f"Ready - fetched from provider at {retrieved_at}."
    return "Ready."


def _cache_freshness_label(metadata: CacheMetadata, request: BacktestRequest) -> str:
    if request.data_mode == "cache_only":
        return "accepted_without_age_check"
    if _is_historical_closed_range(request.end_date):
        return "historical_closed_range"
    return "fresh" if _is_within_recent_cache_ttl(metadata.retrieved_at) else "stale"


def _result_id_for_provider_symbol(
    provider_symbol: str,
    identifiers: ResolvedIdentifiers,
) -> str:
    return identifiers.provider_to_result.get(provider_symbol, provider_symbol)


def _resolve_readiness_identifiers(request: BacktestRequest) -> ResolvedIdentifiers:
    identifiers = resolve_request_identifiers(request)
    defensive_instrument_id = getattr(request, "defensive_instrument_id", None)
    if defensive_instrument_id in {None, "None"}:
        return identifiers
    if identifiers.mode == "legacy":
        raise InvalidAuxiliaryInstrumentError(
            "defensive_instrument_id cannot be used with legacy symbols."
        )
    if defensive_instrument_id not in identifiers.requested_ids:
        raise InvalidAuxiliaryInstrumentError(
            "Defensive instrument must be part of the selected portfolio."
        )
    return identifiers


def _load_native_live_or_cached_prices(
    request: BacktestRequest,
    identifiers: ResolvedIdentifiers,
) -> PriceDataContext:
    symbols = identifiers.provider_symbols
    cache_root = resolve_cache_root()
    raw_path, processed_path = _cache_paths(
        symbols,
        start=request.start_date,
        end=request.end_date,
        cache_root=cache_root,
    )
    warnings: list[str] = []

    processed_cache = _try_load_cached_prices(
        processed_path,
        symbols,
        request,
        description="processed",
        warnings=warnings,
    )
    if processed_cache is not None and _cache_is_usable_for_mode(
        processed_cache.metadata,
        request,
        warnings=warnings,
        description="processed",
    ):
        return _price_context_from_cache(
            request,
            identifiers,
            _trim_to_effective_range(processed_cache.prices, processed_cache.coverage),
            processed_cache.metadata,
            processed_cache.coverage,
            warnings,
        )

    raw_cache = _try_load_cached_prices(
        raw_path,
        symbols,
        request,
        description="raw",
        warnings=warnings,
    )
    if raw_cache is not None and _cache_is_usable_for_mode(
        raw_cache.metadata,
        request,
        warnings=warnings,
        description="raw",
    ):
        effective_raw_prices = _trim_to_effective_range(
            raw_cache.prices,
            raw_cache.coverage,
        )
        processed_prices = align_price_frame(effective_raw_prices)
        processed_prices = _require_symbols(processed_prices, symbols)
        processed_metadata = _cache_metadata_for_prices(
            processed_prices,
            symbols=symbols,
            identifiers=identifiers,
            start=request.start_date,
            end=request.end_date,
            retrieved_at=raw_cache.metadata.retrieved_at,
            price_series_semantics=PROCESSED_PRICE_SERIES_SEMANTICS,
            alignment_policy=ALIGNMENT_POLICY,
            source_prices=effective_raw_prices,
        )
        _try_save_cache(
            processed_prices,
            processed_path,
            processed_metadata,
            warnings,
        )
        return _price_context_from_cache(
            request,
            identifiers,
            processed_prices,
            processed_metadata,
            raw_cache.coverage,
            warnings,
        )

    if request.data_mode == "cache_only":
        raise CacheUnavailableError(
            "No saved market data is available for the requested symbols and date "
            "range. Use automatic or live market data to populate the cache."
        )

    retrieved_at = _utc_now()
    try:
        downloaded_prices = _download_price_history_with_retries(
            symbols,
            start=request.start_date,
            end=_provider_end_date(request.end_date),
            interval=DATA_INTERVAL,
        )
        downloaded_prices = _trim_to_requested_range(
            downloaded_prices,
            start=request.start_date,
            end=request.end_date,
        )
        downloaded_prices = _require_symbols(downloaded_prices, symbols)
        coverage = _validate_requested_coverage(
            downloaded_prices,
            symbols=symbols,
            identifiers=identifiers,
            start=request.start_date,
            end=request.end_date,
        )
        downloaded_prices = _trim_to_effective_range(downloaded_prices, coverage)
        processed_prices = align_price_frame(downloaded_prices)
        processed_prices = _require_symbols(processed_prices, symbols)
    except AdjustedPriceUnavailableError as exc:
        raise AdjustedPriceUnavailableApiError(
            "The market-data provider response did not contain the required "
            "provider-adjusted price field. The simulation was not run with raw "
            "closing prices."
        ) from exc
    except DataValidationError as exc:
        raise ProviderDataUnusableError(
            "Live market data from yfinance was incomplete or invalid for the "
            "requested symbols. Retry real market data later or use saved market "
            "data only if a verified cache exists."
        ) from exc
    except ProviderDataUnusableError:
        raise
    except HistoricalCoverageError:
        raise
    except ExternalDataError:
        raise
    except Exception as exc:
        raise ExternalDataError(
            "Live market data could not be loaded from yfinance. Retry live data "
            "later or use saved market data only if a verified cache exists."
        ) from exc

    raw_metadata = _cache_metadata_for_prices(
        downloaded_prices,
        symbols=symbols,
        identifiers=identifiers,
        start=request.start_date,
        end=request.end_date,
        retrieved_at=retrieved_at,
        price_series_semantics=RAW_PRICE_SERIES_SEMANTICS,
        alignment_policy=None,
    )
    processed_metadata = _cache_metadata_for_prices(
        processed_prices,
        symbols=symbols,
        identifiers=identifiers,
        start=request.start_date,
        end=request.end_date,
        retrieved_at=retrieved_at,
        price_series_semantics=PROCESSED_PRICE_SERIES_SEMANTICS,
        alignment_policy=ALIGNMENT_POLICY,
        source_prices=downloaded_prices,
    )
    _try_save_cache(downloaded_prices, raw_path, raw_metadata, warnings)
    _try_save_cache(processed_prices, processed_path, processed_metadata, warnings)
    result_prices = _rename_provider_columns(processed_prices, identifiers)
    return PriceDataContext(
        prices=result_prices,
        data_source=_metadata(
            requested_mode=request.data_mode,
            actual_source="live",
            provider=DATA_PROVIDER,
            cache_hit=False,
            prices=result_prices,
            symbols=symbols,
            start=request.start_date,
            end=request.end_date,
            retrieved_at=retrieved_at,
            cache_metadata=processed_metadata,
            coverage=coverage,
            warnings=warnings,
            identifiers=identifiers,
        ),
        coverage=coverage,
    )


def _price_context_from_cache(
    request: BacktestRequest,
    identifiers: ResolvedIdentifiers,
    prices: pd.DataFrame,
    cache_metadata: CacheMetadata,
    coverage: CoverageReport,
    warnings: list[str],
) -> PriceDataContext:
    result_prices = _rename_provider_columns(prices, identifiers)
    return PriceDataContext(
        prices=result_prices,
        data_source=_metadata(
            requested_mode=request.data_mode,
            actual_source="cache",
            provider=cache_metadata.provider,
            cache_hit=True,
            prices=result_prices,
            symbols=identifiers.provider_symbols,
            start=request.start_date,
            end=request.end_date,
            retrieved_at=cache_metadata.retrieved_at,
            cache_metadata=cache_metadata,
            coverage=coverage,
            warnings=warnings,
            identifiers=identifiers,
        ),
        coverage=coverage,
    )


def _convert_context_to_reporting_currency(
    request: BacktestRequest,
    identifiers: ResolvedIdentifiers,
    native_context: PriceDataContext,
) -> PriceDataContext:
    reporting_currency = _resolve_reporting_currency(request, identifiers)
    native_currencies = _native_currencies_for_prices(native_context.prices)
    converted = native_context.prices.astype(float).copy()
    fx_metadata: list[FxConversionMetadata] = []
    fx_warnings: list[str] = []
    fx_cache_hits: list[bool] = []
    fx_sources: list[ActualDataSource] = []
    retrieved_values = [native_context.data_source.retrieved_at]

    for source_currency in sorted(set(native_currencies.values())):
        try:
            plan = resolve_fx_conversion(source_currency, reporting_currency)
        except UnsupportedCurrencyConversionError as exc:
            raise UnsupportedCurrencyConversionApiError(str(exc)) from exc

        if plan.use == "identity":
            fx_metadata.append(
                _fx_metadata_from_identity(
                    plan,
                    pd.DatetimeIndex(native_context.prices.index),
                )
            )
            continue

        load_result = _load_fx_for_plan(
            request,
            plan,
            valuation_dates=pd.DatetimeIndex(native_context.prices.index),
        )
        fx_cache_hits.append(load_result.cache_hit)
        fx_sources.append(load_result.actual_source)
        retrieved_values.append(load_result.metadata.retrieved_at)
        fx_warnings.extend(load_result.warnings)
        try:
            alignment = align_fx_rates(
                load_result.rates,
                pd.DatetimeIndex(native_context.prices.index),
                plan,
                max_staleness_days=MAX_FX_STALENESS_CALENDAR_DAYS,
            )
        except FxCoverageError as exc:
            raise FxCoverageInsufficientApiError(
                str(exc),
                requested_start_date=str(request.start_date),
                requested_end_date=str(request.end_date),
                retryable=False,
                recovery_action="Fetch real FX data or choose a compatible date range.",
            ) from exc

        for column, currency in native_currencies.items():
            if currency == source_currency:
                converted[column] = converted[column] * alignment.conversion_rates
        fx_metadata.append(_fx_metadata_from_alignment(plan, alignment))

    converted.index.name = "date"
    data_source = replace(
        native_context.data_source,
        actual_source=(
            "live"
            if native_context.data_source.actual_source == "live"
            or any(source == "live" for source in fx_sources)
            else "cache"
        ),
        cache_hit=native_context.data_source.cache_hit and all(fx_cache_hits),
        retrieved_at=max(retrieved_values),
        returned_symbols=[str(column) for column in converted.columns],
        returned_instrument_ids=(
            [str(column) for column in converted.columns]
            if identifiers.mode == "instrument"
            else []
        ),
        reporting_currency=reporting_currency,
        native_currencies=native_currencies,
        fx_conversions=fx_metadata,
        inflation=_inflation_metadata_for_request(
            request,
            native_context.coverage.effective_start_date,
        ),
        warnings=[*native_context.data_source.warnings, *fx_warnings],
    )
    return PriceDataContext(
        prices=converted.astype(float),
        data_source=data_source,
        coverage=native_context.coverage,
    )


def _native_currencies_for_prices(prices: pd.DataFrame) -> dict[str, str]:
    currencies: dict[str, str] = {}
    for column in prices.columns:
        key = str(column)
        instrument_id = (
            key if key in INSTRUMENT_BY_ID else LEGACY_SYMBOL_TO_INSTRUMENT_ID.get(key)
        )
        listing = (
            None if instrument_id is None else get_preferred_listing(instrument_id)
        )
        currency = None if listing is None else listing.trading_currency
        if currency is None:
            raise FxCurrencyMismatchApiError(
                f"Instrument {key} is missing verified trading-currency metadata.",
                instrument_id=key,
                retryable=False,
                recovery_action=(
                    "Remove the instrument until catalog metadata is corrected."
                ),
            )
        currencies[key] = currency
    return currencies


def _resolve_reporting_currency(
    request: BacktestRequest,
    identifiers: ResolvedIdentifiers,
) -> str:
    if request.reporting_currency is not None:
        return request.reporting_currency
    return _default_reporting_currency(identifiers)


def _default_reporting_currency(identifiers: ResolvedIdentifiers) -> str:
    return "USD" if identifiers.mode == "legacy" else "EUR"


def _inflation_metadata_for_request(
    request: BacktestRequest,
    reference_date: str | None,
) -> InflationMetadata:
    return InflationMetadata(
        inflation_mode=request.inflation_mode,
        fixed_annual_inflation_rate=request.fixed_annual_inflation_rate,
        inflation_policy_version=INFLATION_POLICY_VERSION,
        purchasing_power_reference_date=(
            reference_date if request.inflation_mode == "fixed_assumption" else None
        ),
    )


def _fx_metadata_from_identity(
    plan: FxConversionPlan,
    valuation_dates: pd.DatetimeIndex,
) -> FxConversionMetadata:
    return FxConversionMetadata(
        source_currency=plan.source_currency,
        reporting_currency=plan.reporting_currency,
        provider=None,
        provider_symbol=None,
        numerator_currency=None,
        denominator_currency=None,
        quote_convention=None,
        conversion_method="identity",
        inversion_applied=False,
        effective_start_date=None
        if valuation_dates.empty
        else f"{pd.Timestamp(valuation_dates[0]):%Y-%m-%d}",
        effective_end_date=None
        if valuation_dates.empty
        else f"{pd.Timestamp(valuation_dates[-1]):%Y-%m-%d}",
        max_staleness_calendar_days=0,
        currency_policy_version=CURRENCY_POLICY_VERSION,
    )


def _fx_metadata_from_alignment(
    plan: FxConversionPlan,
    alignment: FxAlignment,
) -> FxConversionMetadata:
    if plan.pair is None:
        return _fx_metadata_from_identity(
            plan,
            pd.DatetimeIndex(alignment.conversion_rates.index),
        )
    return FxConversionMetadata(
        source_currency=plan.source_currency,
        reporting_currency=plan.reporting_currency,
        provider=plan.pair.provider,
        provider_symbol=plan.pair.provider_symbol,
        numerator_currency=plan.pair.numerator_currency,
        denominator_currency=plan.pair.denominator_currency,
        quote_convention=plan.pair.quote_convention,
        conversion_method=plan.use,
        inversion_applied=plan.inversion_applied,
        effective_start_date=alignment.effective_start_date,
        effective_end_date=alignment.effective_end_date,
        max_staleness_calendar_days=alignment.max_staleness_calendar_days,
        currency_policy_version=CURRENCY_POLICY_VERSION,
    )


def _load_fx_for_plan(
    request: BacktestRequest,
    plan: FxConversionPlan,
    *,
    valuation_dates: pd.DatetimeIndex,
) -> FxLoadResult:
    if plan.pair is None or plan.provider_symbol is None:
        raise AssertionError("Identity FX plans should not load provider data.")

    fx_start = pd.Timestamp(valuation_dates[0]) - pd.Timedelta(
        days=MAX_FX_STALENESS_CALENDAR_DAYS
    )
    fx_end = pd.Timestamp(valuation_dates[-1])
    cache_root = resolve_cache_root()
    path = _fx_cache_path(plan.pair, start=fx_start, end=fx_end, cache_root=cache_root)
    warnings: list[str] = []

    cached = _try_load_fx_cache(path, plan.pair, request, start=fx_start, end=fx_end)
    if cached is not None and _cache_is_usable_for_mode(
        cached.metadata,
        request,
        warnings=warnings,
        description="fx",
    ):
        return FxLoadResult(
            rates=cached.prices[plan.provider_symbol],
            metadata=cached.metadata,
            actual_source="cache",
            cache_hit=True,
            warnings=warnings,
        )

    if request.data_mode == "cache_only":
        raise CacheUnavailableError(
            "No saved FX data is available for the requested currency conversion."
        )

    retrieved_at = _utc_now()
    try:
        rates = _download_fx_history_with_retries(
            plan.provider_symbol,
            start=f"{fx_start:%Y-%m-%d}",
            end=_provider_end_date(fx_end),
            interval=FX_INTERVAL,
        )
        rates = _trim_to_requested_range(
            rates,
            start=fx_start,
            end=fx_end,
        )
        metadata = _fx_cache_metadata(
            rates,
            pair=plan.pair,
            start=fx_start,
            end=fx_end,
            retrieved_at=retrieved_at,
        )
        _try_save_cache(rates, path, metadata, warnings)
        return FxLoadResult(
            rates=rates[plan.provider_symbol],
            metadata=metadata,
            actual_source="live",
            cache_hit=False,
            warnings=warnings,
        )
    except DataValidationError as exc:
        raise FxRateUnavailableApiError(
            "The FX provider response was empty, malformed, or unusable.",
            retryable=True,
            recovery_action="Retry real FX data later or use verified saved data.",
        ) from exc
    except ExternalDataError as exc:
        raise FxRateUnavailableApiError(
            "Live FX data could not be loaded from yfinance.",
            retryable=True,
            recovery_action="Retry real FX data later or use verified saved data.",
        ) from exc


def _try_load_fx_cache(
    path: Path,
    pair: FxPairDefinition,
    request: BacktestRequest,
    *,
    start: object,
    end: object,
) -> CachedPriceFrame | None:
    if not cache_exists(path):
        return None
    try:
        metadata = load_cache_metadata(path)
        _validate_fx_cache_metadata(metadata, pair=pair, start=start, end=end)
        prices = _require_symbols(load_price_frame(path), [pair.provider_symbol])
        _validate_cache_frame_matches_metadata(prices, metadata)
        coverage = _fx_coverage_from_metadata(metadata, pair)
        return CachedPriceFrame(prices=prices, metadata=metadata, coverage=coverage)
    except Exception as exc:
        if request.data_mode == "cache_only":
            raise CacheCorruptError(
                "Saved FX data is unreadable or incompatible."
            ) from exc
        return None


def _download_fx_history_with_retries(
    provider_symbol: str,
    *,
    start: object,
    end: object,
    interval: str,
) -> pd.DataFrame:
    last_error: Exception | None = None
    for attempt in range(1, PROVIDER_MAX_ATTEMPTS + 1):
        try:
            logger.info(
                "fx_provider_request",
                extra={
                    "provider": FX_PROVIDER,
                    "symbol": provider_symbol,
                    "start": str(start),
                    "end": str(end),
                    "attempt": attempt,
                },
            )
            return download_fx_history(
                provider_symbol,
                start=start,
                end=end,
                interval=interval,
            )
        except DataValidationError:
            raise
        except Exception as exc:
            last_error = exc
            category = _provider_error_category(exc)
            if (
                not _provider_error_is_retryable(category)
                or attempt == PROVIDER_MAX_ATTEMPTS
            ):
                _raise_provider_error(category, exc)
            time.sleep(PROVIDER_BACKOFF_SECONDS * attempt)
    if last_error is not None:
        _raise_provider_error(_provider_error_category(last_error), last_error)
    raise ExternalDataError("Live FX data could not be loaded from yfinance.")


def _fx_cache_metadata(
    prices: pd.DataFrame,
    *,
    pair: FxPairDefinition,
    start: object,
    end: object,
    retrieved_at: str,
) -> CacheMetadata:
    return CacheMetadata(
        format_version=CACHE_FORMAT_VERSION,
        provider=pair.provider,
        interval=FX_INTERVAL,
        requested_symbols=[pair.provider_symbol],
        requested_start_date=_date_key(start),
        requested_end_date=_date_key(end),
        actual_start_date=_frame_boundary(prices, "start"),
        actual_end_date=_frame_boundary(prices, "end"),
        retrieved_at=retrieved_at,
        price_series_semantics=FX_PRICE_SERIES_SEMANTICS,
        price_policy_version=PRICE_POLICY_VERSION,
        price_field=FX_PRICE_FIELD,
        adjustment_basis=FX_ADJUSTMENT_BASIS,
        distributions_adjusted=False,
        splits_adjusted=False,
        series_kind=FX_SERIES_KIND,
        validation_policy=VALIDATION_POLICY,
        alignment_policy=None,
        series=[
            CacheSeriesMetadata(
                requested_symbol=pair.provider_symbol,
                provider_symbol=pair.provider_symbol,
                instrument_id=None,
                listing_id=None,
                provider=pair.provider,
                currency=pair.denominator_currency,
                series_type=FX_SERIES_KIND,
                actual_start_date=_frame_boundary(prices, "start"),
                actual_end_date=_frame_boundary(prices, "end"),
                observation_count=int(prices[pair.provider_symbol].dropna().shape[0]),
            )
        ],
        currency_policy_version=CURRENCY_POLICY_VERSION,
        numerator_currency=pair.numerator_currency,
        denominator_currency=pair.denominator_currency,
        quote_convention=pair.quote_convention,
    )


def _validate_fx_cache_metadata(
    metadata: CacheMetadata,
    *,
    pair: FxPairDefinition,
    start: object,
    end: object,
) -> None:
    if metadata.provider != pair.provider:
        raise CacheMetadataMismatchError("FX cache provider does not match.")
    if metadata.interval != FX_INTERVAL:
        raise CacheMetadataMismatchError("FX cache interval does not match.")
    if metadata.requested_symbols != [pair.provider_symbol]:
        raise CacheMetadataMismatchError("FX cache provider symbol does not match.")
    if metadata.requested_start_date != _date_key(start):
        raise CacheMetadataMismatchError("FX cache start date does not match.")
    if metadata.requested_end_date != _date_key(end):
        raise CacheMetadataMismatchError("FX cache end date does not match.")
    if metadata.price_series_semantics != FX_PRICE_SERIES_SEMANTICS:
        raise CacheMetadataMismatchError("FX cache semantics are unsupported.")
    if metadata.price_field != FX_PRICE_FIELD:
        raise CacheMetadataMismatchError("FX cache must use Close rates.")
    if metadata.adjustment_basis != FX_ADJUSTMENT_BASIS:
        raise CacheMetadataMismatchError("FX cache adjustment basis does not match.")
    if metadata.series_kind != FX_SERIES_KIND:
        raise CacheMetadataMismatchError("FX cache series kind does not match.")
    if metadata.currency_policy_version != CURRENCY_POLICY_VERSION:
        raise CacheMetadataMismatchError("FX cache currency policy does not match.")
    if metadata.numerator_currency != pair.numerator_currency:
        raise CacheMetadataMismatchError("FX cache numerator currency does not match.")
    if metadata.denominator_currency != pair.denominator_currency:
        raise CacheMetadataMismatchError(
            "FX cache denominator currency does not match."
        )
    if metadata.quote_convention != pair.quote_convention:
        raise CacheMetadataMismatchError("FX cache quote convention does not match.")
    if metadata.actual_start_date is None or metadata.actual_end_date is None:
        raise CacheMetadataMismatchError("FX cache is missing actual date boundaries.")
    _parse_utc_timestamp(metadata.retrieved_at)


def _fx_coverage_from_metadata(
    metadata: CacheMetadata,
    pair: FxPairDefinition,
) -> CoverageReport:
    if metadata.actual_start_date is None or metadata.actual_end_date is None:
        raise CacheMetadataMismatchError("FX cache is missing actual date boundaries.")
    series = [
        SeriesCoverage(
            requested_id=pair.provider_symbol,
            provider_symbol=pair.provider_symbol,
            display_name=f"{pair.numerator_currency}/{pair.denominator_currency} FX",
            provider=pair.provider,
            listing_id=None,
            series_type=FX_SERIES_KIND,
            currency=pair.denominator_currency,
            adjustment_basis=FX_ADJUSTMENT_BASIS,
            requested_start_date=metadata.requested_start_date,
            requested_end_date=metadata.requested_end_date,
            available_start_date=metadata.actual_start_date,
            available_end_date=metadata.actual_end_date,
            effective_start_date=metadata.actual_start_date,
            effective_end_date=metadata.actual_end_date,
            observation_count=metadata.series[0].observation_count,
            boundary_tolerance_days=MAX_FX_STALENESS_CALENDAR_DAYS,
            internal_gap_limit_days=MAX_FX_STALENESS_CALENDAR_DAYS,
        )
    ]
    return CoverageReport(
        effective_start_date=metadata.actual_start_date,
        effective_end_date=metadata.actual_end_date,
        series=series,
    )


def _fx_cache_path(
    pair: FxPairDefinition,
    *,
    start: object,
    end: object,
    cache_root: Path,
) -> Path:
    key = build_cache_key(
        [pair.provider_symbol],
        _date_key(start),
        _date_key(end),
        interval=FX_INTERVAL,
        provider=pair.provider,
        price_policy_version=PRICE_POLICY_VERSION,
        price_field=FX_PRICE_FIELD,
        adjustment_basis=FX_ADJUSTMENT_BASIS,
        series_kind=FX_SERIES_KIND,
        currency_policy_version=CURRENCY_POLICY_VERSION,
        extra_identity=(
            pair.numerator_currency,
            pair.denominator_currency,
            pair.quote_convention,
        ),
    )
    return get_cache_dir("fx", cache_root) / key


def _try_load_cached_prices(
    path: Path,
    symbols: list[str],
    request: BacktestRequest,
    *,
    description: str,
    warnings: list[str],
) -> CachedPriceFrame | None:
    if not cache_exists(path):
        return None

    try:
        metadata = load_cache_metadata(path)
        _validate_cache_metadata(
            metadata,
            symbols=symbols,
            identifiers=resolve_request_identifiers(request),
            start=request.start_date,
            end=request.end_date,
        )
        prices = _require_symbols(load_price_frame(path), symbols)
        _validate_cache_frame_matches_metadata(prices, metadata)
        identifiers = resolve_request_identifiers(request)
        coverage = (
            _coverage_from_metadata(
                metadata,
                symbols=symbols,
                identifiers=identifiers,
                start=request.start_date,
                end=request.end_date,
            )
            if metadata.price_series_semantics == PROCESSED_PRICE_SERIES_SEMANTICS
            else _analyze_coverage(
                prices,
                symbols=symbols,
                identifiers=identifiers,
                start=request.start_date,
                end=request.end_date,
            )
        )
        logger.info(
            "market_data_cache_hit",
            extra={
                "cache_kind": description,
                "symbols": ",".join(symbols),
                "effective_start": coverage.effective_start_date,
                "effective_end": coverage.effective_end_date,
            },
        )
        return CachedPriceFrame(prices=prices, metadata=metadata, coverage=coverage)
    except Exception as exc:
        message = (
            f"Saved {description} market data could not be read for the requested "
            "symbols and date range."
        )
        if (
            isinstance(exc, CacheMetadataMismatchError)
            and request.data_mode == "cache_only"
        ):
            raise
        if request.data_mode == "cache_only":
            raise CacheCorruptError(message) from exc
        logger.info(
            "market_data_cache_rejected",
            extra={
                "cache_kind": description,
                "symbols": ",".join(symbols),
                "reason": exc.__class__.__name__,
            },
        )
        warnings.append(f"{message} The provider was contacted instead.")
        return None


def _cache_is_usable_for_mode(
    metadata: CacheMetadata,
    request: BacktestRequest,
    *,
    warnings: list[str],
    description: str,
) -> bool:
    if request.data_mode == "cache_only":
        return True
    if _is_historical_closed_range(request.end_date):
        return True
    if _is_within_recent_cache_ttl(metadata.retrieved_at):
        return True

    warnings.append(
        f"Saved {description} market data is older than the live-data freshness "
        "policy. The provider was contacted instead."
    )
    return False


def _try_save_cache(
    prices: pd.DataFrame,
    path: Path,
    metadata: CacheMetadata,
    warnings: list[str],
) -> None:
    try:
        save_price_frame_with_metadata(prices, path, metadata)
    except Exception:
        warnings.append("Market data was loaded but could not be written to cache.")


def _download_price_history_with_retries(
    symbols: list[str],
    *,
    start: object,
    end: object,
    interval: str,
) -> pd.DataFrame:
    last_error: Exception | None = None
    for attempt in range(1, PROVIDER_MAX_ATTEMPTS + 1):
        try:
            logger.info(
                "market_data_provider_request",
                extra={
                    "provider": DATA_PROVIDER,
                    "symbols": ",".join(symbols),
                    "start": str(start),
                    "end": str(end),
                    "attempt": attempt,
                },
            )
            return download_price_history(
                symbols,
                start=start,
                end=end,
                interval=interval,
            )
        except DataValidationError:
            raise
        except Exception as exc:
            last_error = exc
            category = _provider_error_category(exc)
            if (
                not _provider_error_is_retryable(category)
                or attempt == PROVIDER_MAX_ATTEMPTS
            ):
                logger.info(
                    "market_data_provider_failure",
                    extra={
                        "provider": DATA_PROVIDER,
                        "symbols": ",".join(symbols),
                        "start": str(start),
                        "end": str(end),
                        "category": category,
                        "attempts": attempt,
                    },
                )
                _raise_provider_error(category, exc)
            logger.info(
                "market_data_provider_retry",
                extra={
                    "provider": DATA_PROVIDER,
                    "symbols": ",".join(symbols),
                    "category": category,
                    "attempt": attempt,
                },
            )
            time.sleep(PROVIDER_BACKOFF_SECONDS * attempt)
    if last_error is None:
        raise ExternalDataError(
            "Live market data could not be loaded from yfinance.",
            retryable=True,
            recovery_action="Retry real market data later.",
        )
    _raise_provider_error(_provider_error_category(last_error), last_error)
    raise AssertionError("Provider error helper must raise.")


def _provider_error_category(exc: Exception) -> str:
    message = str(exc).lower()
    if isinstance(exc, TimeoutError) or "timeout" in message or "timed out" in message:
        return "timeout"
    if "rate limit" in message or "too many requests" in message or "429" in message:
        return "rate_limit"
    if isinstance(exc, (ConnectionError, OSError)):
        return "connection"
    if "invalid symbol" in message or "delisted" in message or "not found" in message:
        return "invalid_symbol"
    return "temporary"


def _provider_error_is_retryable(category: str) -> bool:
    return category in {"timeout", "connection", "rate_limit", "temporary"}


def _raise_provider_error(category: str, exc: Exception) -> None:
    message = (
        "Live market data could not be loaded from yfinance. Retry real market "
        "data later or use saved market data only if a verified cache exists."
    )
    recovery_action = "Retry real market data later."
    if category == "timeout":
        raise ProviderTimeoutError(
            "The market-data provider timed out while loading real observations.",
            retryable=True,
            recovery_action=recovery_action,
        ) from exc
    if category == "rate_limit":
        raise ProviderRateLimitError(
            "The market-data provider is rate limiting requests.",
            retryable=True,
            recovery_action=recovery_action,
        ) from exc
    if category == "invalid_symbol":
        raise InvalidExactSeriesError(
            "The configured exact provider symbol could not be loaded.",
            retryable=False,
            recovery_action=(
                "Remove the instrument until catalog metadata is corrected."
            ),
        ) from exc
    raise ProviderTemporaryFailureError(
        message,
        retryable=True,
        recovery_action=recovery_action,
    ) from exc


def _cache_metadata_for_prices(
    prices: pd.DataFrame,
    *,
    symbols: list[str],
    identifiers: ResolvedIdentifiers,
    start: object,
    end: object,
    retrieved_at: str,
    price_series_semantics: str,
    alignment_policy: str | None,
    source_prices: pd.DataFrame | None = None,
) -> CacheMetadata:
    observation_prices = source_prices if source_prices is not None else prices
    return CacheMetadata(
        format_version=CACHE_FORMAT_VERSION,
        provider=DATA_PROVIDER,
        interval=DATA_INTERVAL,
        requested_symbols=_normalized_cache_symbols(symbols),
        requested_start_date=str(start),
        requested_end_date=str(end),
        actual_start_date=_frame_boundary(prices, "start"),
        actual_end_date=_frame_boundary(prices, "end"),
        retrieved_at=retrieved_at,
        price_series_semantics=price_series_semantics,
        price_policy_version=PRICE_POLICY_VERSION,
        price_field=PRICE_FIELD,
        adjustment_basis=ADJUSTMENT_BASIS,
        distributions_adjusted=YFINANCE_ADJUSTED_CLOSE_POLICY.distributions_adjusted,
        splits_adjusted=YFINANCE_ADJUSTED_CLOSE_POLICY.splits_adjusted,
        series_kind=SERIES_KIND,
        validation_policy=VALIDATION_POLICY,
        alignment_policy=alignment_policy,
        series=_cache_series_metadata(observation_prices, symbols, identifiers),
    )


def _validate_cache_metadata(
    metadata: CacheMetadata,
    *,
    symbols: list[str],
    identifiers: ResolvedIdentifiers,
    start: object,
    end: object,
) -> None:
    if metadata.provider != DATA_PROVIDER:
        raise CacheMetadataMismatchError("Cache provider does not match this request.")
    if metadata.interval != DATA_INTERVAL:
        raise CacheMetadataMismatchError("Cache interval does not match this request.")
    if metadata.requested_symbols != _normalized_cache_symbols(symbols):
        raise CacheMetadataMismatchError("Cache symbols do not match this request.")
    if metadata.requested_start_date != str(start):
        raise CacheMetadataMismatchError(
            "Cache start date does not match this request."
        )
    if metadata.requested_end_date != str(end):
        raise CacheMetadataMismatchError("Cache end date does not match this request.")
    if metadata.price_series_semantics not in {
        RAW_PRICE_SERIES_SEMANTICS,
        PROCESSED_PRICE_SERIES_SEMANTICS,
    }:
        raise CacheMetadataMismatchError(
            "Cache price-series semantics are unsupported."
        )
    if metadata.price_policy_version != PRICE_POLICY_VERSION:
        raise IncompatiblePriceBasisError(
            "Cache price-policy version does not match this engine."
        )
    if metadata.price_field != PRICE_FIELD:
        raise IncompatiblePriceBasisError(
            "Cache price field does not match this engine."
        )
    if metadata.adjustment_basis != ADJUSTMENT_BASIS:
        raise IncompatiblePriceBasisError(
            "Cache adjustment basis does not match this policy."
        )
    if (
        metadata.distributions_adjusted
        != YFINANCE_ADJUSTED_CLOSE_POLICY.distributions_adjusted
    ):
        raise IncompatiblePriceBasisError(
            "Cache distribution-adjustment metadata does not match this policy."
        )
    if metadata.splits_adjusted != YFINANCE_ADJUSTED_CLOSE_POLICY.splits_adjusted:
        raise IncompatiblePriceBasisError(
            "Cache split-adjustment metadata does not match this policy."
        )
    if metadata.series_kind != SERIES_KIND:
        raise IncompatiblePriceBasisError(
            "Cache series-kind metadata does not match this policy."
        )
    if metadata.validation_policy != VALIDATION_POLICY:
        raise CacheMetadataMismatchError(
            "Cache validation policy does not match this application."
        )
    _parse_utc_timestamp(metadata.retrieved_at)
    if metadata.actual_start_date is None or metadata.actual_end_date is None:
        raise ValueError("Cache metadata is missing actual date boundaries.")
    _validate_cache_series_metadata(metadata, symbols=symbols, identifiers=identifiers)


def _validate_cache_frame_matches_metadata(
    prices: pd.DataFrame,
    metadata: CacheMetadata,
) -> None:
    if _frame_boundary(prices, "start") != metadata.actual_start_date:
        raise CacheMetadataMismatchError(
            "Cache actual start date does not match the CSV."
        )
    if _frame_boundary(prices, "end") != metadata.actual_end_date:
        raise CacheMetadataMismatchError(
            "Cache actual end date does not match the CSV."
        )


def _cache_series_metadata(
    prices: pd.DataFrame,
    symbols: list[str],
    identifiers: ResolvedIdentifiers,
) -> list[CacheSeriesMetadata]:
    rows: list[CacheSeriesMetadata] = []
    for symbol in symbols:
        identity = _cache_identity_for_symbol(symbol, identifiers)
        first_observation, last_observation = _symbol_observation_boundaries(
            prices,
            symbol,
        )
        observation_count = int(prices[symbol].dropna().shape[0])
        rows.append(
            CacheSeriesMetadata(
                requested_symbol=symbol,
                provider_symbol=symbol,
                instrument_id=identity.instrument_id,
                listing_id=identity.listing_id,
                provider=identity.provider,
                currency=identity.currency,
                series_type=identity.series_type,
                actual_start_date=first_observation,
                actual_end_date=last_observation,
                observation_count=observation_count,
            )
        )
    return rows


def _validate_cache_series_metadata(
    metadata: CacheMetadata,
    *,
    symbols: list[str],
    identifiers: ResolvedIdentifiers,
) -> None:
    by_symbol = {row.provider_symbol: row for row in metadata.series}
    if set(by_symbol) != set(symbols):
        raise CacheMetadataMismatchError(
            "Cache series metadata does not match requested symbols."
        )
    for symbol in symbols:
        expected = _cache_identity_for_symbol(symbol, identifiers)
        row = by_symbol[symbol]
        if row.requested_symbol != symbol:
            raise CacheMetadataMismatchError(
                "Cache requested-symbol metadata does not match."
            )
        if row.provider != DATA_PROVIDER:
            raise CacheMetadataMismatchError("Cache provider metadata does not match.")
        if row.instrument_id != expected.instrument_id:
            raise CacheMetadataMismatchError(
                "Cache instrument identity does not match."
            )
        if row.listing_id != expected.listing_id:
            raise CacheMetadataMismatchError("Cache listing identity does not match.")
        if row.currency != expected.currency:
            raise CacheMetadataMismatchError("Cache currency metadata does not match.")
        if row.series_type != expected.series_type:
            raise CacheMetadataMismatchError(
                "Cache series type metadata does not match."
            )
        if row.series_type != "exact_market_price":
            raise CacheMetadataMismatchError(
                "Cache series is not exact market-price history."
            )
        if row.instrument_id is None or row.listing_id is None or row.currency is None:
            raise CacheMetadataMismatchError(
                "Cache metadata cannot prove exact instrument identity."
            )
        if row.observation_count < MIN_EFFECTIVE_OBSERVATIONS:
            raise CacheMetadataMismatchError(
                "Cache metadata does not contain enough real observations."
            )


@dataclass(frozen=True)
class _CacheIdentity:
    instrument_id: str | None
    listing_id: str | None
    provider: str
    currency: str | None
    series_type: str


def _cache_identity_for_symbol(
    provider_symbol: str,
    identifiers: ResolvedIdentifiers,
) -> _CacheIdentity:
    if identifiers.mode == "instrument":
        mapping = next(
            item
            for item in identifiers.instrument_mappings
            if item.provider_symbol == provider_symbol
        )
        listing = get_preferred_listing(mapping.instrument_id)
        return _CacheIdentity(
            instrument_id=mapping.instrument_id,
            listing_id=mapping.listing_id,
            provider=mapping.provider,
            currency=None if listing is None else listing.trading_currency,
            series_type=mapping.series_type,
        )

    instrument_id = LEGACY_SYMBOL_TO_INSTRUMENT_ID.get(provider_symbol)
    listing = None if instrument_id is None else get_preferred_listing(instrument_id)
    series = None if instrument_id is None else get_historical_series(instrument_id)
    return _CacheIdentity(
        instrument_id=instrument_id,
        listing_id=None if listing is None else listing.id,
        provider=DATA_PROVIDER,
        currency=None if listing is None else listing.trading_currency,
        series_type="exact_market_price" if series is None else series.series_type,
    )


def _validate_requested_coverage(
    prices: pd.DataFrame,
    *,
    symbols: list[str],
    identifiers: ResolvedIdentifiers,
    start: object,
    end: object,
) -> CoverageReport:
    return _analyze_coverage(
        prices,
        symbols=symbols,
        identifiers=identifiers,
        start=start,
        end=end,
    )


def _analyze_coverage(
    prices: pd.DataFrame,
    *,
    symbols: list[str],
    identifiers: ResolvedIdentifiers,
    start: object,
    end: object,
) -> CoverageReport:
    requested_start = pd.Timestamp(str(start))
    requested_end = pd.Timestamp(str(end))
    series_reports: list[SeriesCoverage] = []

    for symbol in symbols:
        identity = _cache_identity_for_symbol(symbol, identifiers)
        label = identity.instrument_id or symbol
        observed = _symbol_observation_dates(prices, symbol)
        boundary_tolerance = _boundary_tolerance(identity)
        internal_gap_limit = _internal_gap_limit(identity)
        first_observation = _date_or_none(
            observed.min() if not observed.empty else None
        )
        last_observation = _date_or_none(observed.max() if not observed.empty else None)
        if observed.empty:
            raise HistoricalCoverageError(
                f"Historical coverage unavailable for {label}. No valid real "
                "observations were returned for the requested range.",
                instrument_id=label,
                requested_start_date=f"{requested_start:%Y-%m-%d}",
                requested_end_date=f"{requested_end:%Y-%m-%d}",
                retryable=False,
                recovery_action="Change the date range or remove the instrument.",
            )

        effective_observations = observed[
            (observed >= requested_start) & (observed <= requested_end)
        ]
        if effective_observations.empty:
            raise HistoricalCoverageError(
                f"Historical coverage unavailable for {label}. No real observations "
                "overlap the requested range.",
                instrument_id=label,
                requested_start_date=f"{requested_start:%Y-%m-%d}",
                requested_end_date=f"{requested_end:%Y-%m-%d}",
                available_start_date=first_observation,
                available_end_date=last_observation,
                retryable=False,
                recovery_action="Change the date range or remove the instrument.",
            )

        first_effective = pd.Timestamp(effective_observations.min())
        last_effective = pd.Timestamp(effective_observations.max())
        _raise_if_boundary_gap_is_material(
            label=label,
            requested_start=requested_start,
            requested_end=requested_end,
            first_effective=first_effective,
            last_effective=last_effective,
            available_start_date=first_observation,
            available_end_date=last_observation,
            boundary_tolerance=boundary_tolerance,
        )
        _raise_if_internal_gap_is_suspicious(
            label=label,
            observed=effective_observations,
            gap_limit=internal_gap_limit,
            start=requested_start,
            end=requested_end,
            available_start_date=first_observation,
            available_end_date=last_observation,
        )
        if len(effective_observations) < MIN_EFFECTIVE_OBSERVATIONS:
            raise InsufficientObservationsError(
                f"Historical coverage for {label} has too few real observations "
                "for this analysis.",
                instrument_id=label,
                requested_start_date=f"{requested_start:%Y-%m-%d}",
                requested_end_date=f"{requested_end:%Y-%m-%d}",
                available_start_date=first_observation,
                available_end_date=last_observation,
                effective_start_date=f"{first_effective:%Y-%m-%d}",
                effective_end_date=f"{last_effective:%Y-%m-%d}",
                retryable=False,
                recovery_action="Choose a longer date range or remove the instrument.",
            )

        series_reports.append(
            SeriesCoverage(
                requested_id=label,
                provider_symbol=symbol,
                display_name=_display_name_for_identity(identity, symbol),
                provider=identity.provider,
                listing_id=identity.listing_id,
                series_type=identity.series_type,
                currency=identity.currency,
                adjustment_basis=ADJUSTMENT_BASIS,
                requested_start_date=f"{requested_start:%Y-%m-%d}",
                requested_end_date=f"{requested_end:%Y-%m-%d}",
                available_start_date=first_observation,
                available_end_date=last_observation,
                effective_start_date=f"{first_effective:%Y-%m-%d}",
                effective_end_date=f"{last_effective:%Y-%m-%d}",
                observation_count=len(effective_observations),
                boundary_tolerance_days=boundary_tolerance.days,
                internal_gap_limit_days=internal_gap_limit.days,
            )
        )

    effective_start = max(
        _required_timestamp(report.effective_start_date) for report in series_reports
    )
    effective_end = min(
        _required_timestamp(report.effective_end_date) for report in series_reports
    )
    if effective_start > effective_end:
        raise NoCommonEffectiveRangeError(
            "Selected instruments do not have a common effective historical range.",
            requested_start_date=f"{requested_start:%Y-%m-%d}",
            requested_end_date=f"{requested_end:%Y-%m-%d}",
            effective_start_date=f"{effective_start:%Y-%m-%d}",
            effective_end_date=f"{effective_end:%Y-%m-%d}",
            retryable=False,
            recovery_action="Change the date range or remove a limiting instrument.",
        )

    return CoverageReport(
        effective_start_date=f"{effective_start:%Y-%m-%d}",
        effective_end_date=f"{effective_end:%Y-%m-%d}",
        series=series_reports,
    )


def _coverage_from_metadata(
    metadata: CacheMetadata,
    *,
    symbols: list[str],
    identifiers: ResolvedIdentifiers,
    start: object,
    end: object,
) -> CoverageReport:
    requested_start = pd.Timestamp(str(start))
    requested_end = pd.Timestamp(str(end))
    rows_by_symbol = {row.provider_symbol: row for row in metadata.series}
    reports: list[SeriesCoverage] = []
    for symbol in symbols:
        row = rows_by_symbol[symbol]
        identity = _cache_identity_for_symbol(symbol, identifiers)
        label = identity.instrument_id or symbol
        if row.actual_start_date is None or row.actual_end_date is None:
            raise CacheMetadataMismatchError(
                "Cache metadata is missing real-observation boundaries."
            )
        if row.observation_count < MIN_EFFECTIVE_OBSERVATIONS:
            raise InsufficientObservationsError(
                f"Historical coverage for {label} has too few real observations.",
                instrument_id=label,
                requested_start_date=f"{requested_start:%Y-%m-%d}",
                requested_end_date=f"{requested_end:%Y-%m-%d}",
                available_start_date=row.actual_start_date,
                available_end_date=row.actual_end_date,
                retryable=False,
                recovery_action="Choose a longer date range or remove the instrument.",
            )
        first_effective = pd.Timestamp(row.actual_start_date)
        last_effective = pd.Timestamp(row.actual_end_date)
        boundary_tolerance = _boundary_tolerance(identity)
        _raise_if_boundary_gap_is_material(
            label=label,
            requested_start=requested_start,
            requested_end=requested_end,
            first_effective=first_effective,
            last_effective=last_effective,
            available_start_date=row.actual_start_date,
            available_end_date=row.actual_end_date,
            boundary_tolerance=boundary_tolerance,
        )
        reports.append(
            SeriesCoverage(
                requested_id=label,
                provider_symbol=symbol,
                display_name=_display_name_for_identity(identity, symbol),
                provider=identity.provider,
                listing_id=identity.listing_id,
                series_type=identity.series_type,
                currency=identity.currency,
                adjustment_basis=ADJUSTMENT_BASIS,
                requested_start_date=f"{requested_start:%Y-%m-%d}",
                requested_end_date=f"{requested_end:%Y-%m-%d}",
                available_start_date=row.actual_start_date,
                available_end_date=row.actual_end_date,
                effective_start_date=row.actual_start_date,
                effective_end_date=row.actual_end_date,
                observation_count=row.observation_count,
                boundary_tolerance_days=boundary_tolerance.days,
                internal_gap_limit_days=_internal_gap_limit(identity).days,
            )
        )
    effective_start = max(
        _required_timestamp(report.effective_start_date) for report in reports
    )
    effective_end = min(
        _required_timestamp(report.effective_end_date) for report in reports
    )
    if effective_start > effective_end:
        raise NoCommonEffectiveRangeError(
            "Selected instruments do not have a common effective historical range.",
            requested_start_date=f"{requested_start:%Y-%m-%d}",
            requested_end_date=f"{requested_end:%Y-%m-%d}",
            effective_start_date=f"{effective_start:%Y-%m-%d}",
            effective_end_date=f"{effective_end:%Y-%m-%d}",
            retryable=False,
            recovery_action="Change the date range or remove a limiting instrument.",
        )
    return CoverageReport(
        effective_start_date=f"{effective_start:%Y-%m-%d}",
        effective_end_date=f"{effective_end:%Y-%m-%d}",
        series=reports,
    )


def _raise_if_boundary_gap_is_material(
    *,
    label: str,
    requested_start: pd.Timestamp,
    requested_end: pd.Timestamp,
    first_effective: pd.Timestamp,
    last_effective: pd.Timestamp,
    available_start_date: str | None,
    available_end_date: str | None,
    boundary_tolerance: timedelta,
) -> None:
    start_gap = first_effective - requested_start
    if start_gap > boundary_tolerance:
        raise StartCoverageUnavailableError(
            f"Historical coverage for {label} starts materially after the "
            "requested start date.",
            instrument_id=label,
            requested_start_date=f"{requested_start:%Y-%m-%d}",
            requested_end_date=f"{requested_end:%Y-%m-%d}",
            available_start_date=available_start_date,
            available_end_date=available_end_date,
            effective_start_date=f"{first_effective:%Y-%m-%d}",
            effective_end_date=f"{last_effective:%Y-%m-%d}",
            retryable=False,
            recovery_action="Choose a later start date or remove the instrument.",
        )
    end_gap = requested_end - last_effective
    if end_gap > boundary_tolerance:
        raise EndCoverageUnavailableError(
            f"Historical coverage for {label} ends materially before the "
            "requested end date.",
            instrument_id=label,
            requested_start_date=f"{requested_start:%Y-%m-%d}",
            requested_end_date=f"{requested_end:%Y-%m-%d}",
            available_start_date=available_start_date,
            available_end_date=available_end_date,
            effective_start_date=f"{first_effective:%Y-%m-%d}",
            effective_end_date=f"{last_effective:%Y-%m-%d}",
            retryable=False,
            recovery_action="Choose an earlier end date or remove the instrument.",
        )


def _raise_if_internal_gap_is_suspicious(
    *,
    label: str,
    observed: pd.DatetimeIndex,
    gap_limit: timedelta,
    start: pd.Timestamp,
    end: pd.Timestamp,
    available_start_date: str | None,
    available_end_date: str | None,
) -> None:
    if len(observed) < 2:
        return
    gaps = pd.Series(observed).diff().dropna()
    if gaps.empty:
        return
    largest_gap = gaps.max()
    if largest_gap > pd.Timedelta(gap_limit):
        gap_index = int(gaps.idxmax())
        previous_date = pd.Timestamp(observed[gap_index - 1]).strftime("%Y-%m-%d")
        next_date = pd.Timestamp(observed[gap_index]).strftime("%Y-%m-%d")
        raise InvalidExactSeriesError(
            f"Historical data for {label} has a suspicious internal gap from "
            f"{previous_date} to {next_date}.",
            instrument_id=label,
            requested_start_date=f"{start:%Y-%m-%d}",
            requested_end_date=f"{end:%Y-%m-%d}",
            available_start_date=available_start_date,
            available_end_date=available_end_date,
            retryable=True,
            recovery_action="Retry the provider or choose saved data if verified.",
        )


def _symbol_observation_boundaries(
    prices: pd.DataFrame,
    symbol: str,
) -> tuple[str | None, str | None]:
    if symbol not in prices:
        return None, None
    observed = prices[symbol].dropna()
    if observed.empty:
        return None, None
    return (
        pd.Timestamp(observed.index[0]).strftime("%Y-%m-%d"),
        pd.Timestamp(observed.index[-1]).strftime("%Y-%m-%d"),
    )


def _symbol_observation_dates(
    prices: pd.DataFrame,
    symbol: str,
) -> pd.DatetimeIndex:
    if symbol not in prices:
        return pd.DatetimeIndex([], name="date")
    observed = prices[symbol].dropna()
    if observed.empty:
        return pd.DatetimeIndex([], name="date")
    index = pd.DatetimeIndex(observed.index).sort_values()
    index.name = "date"
    return index


def _date_or_none(value: object | None) -> str | None:
    if value is None:
        return None
    timestamp = pd.Timestamp(str(value))
    return timestamp.strftime("%Y-%m-%d")


def _date_key(value: object) -> str:
    return pd.Timestamp(str(value)).strftime("%Y-%m-%d")


def _required_timestamp(value: str | None) -> pd.Timestamp:
    if value is None:
        raise NoCommonEffectiveRangeError(
            "A coverage record is missing an effective market-observation date.",
            retryable=False,
            recovery_action="Retry real market data or clear the affected cache entry.",
        )
    return pd.Timestamp(value)


def _boundary_tolerance(identity: _CacheIdentity) -> timedelta:
    if _is_crypto_identity(identity):
        return CRYPTO_BOUNDARY_TOLERANCE
    if identity.instrument_id is None:
        return EXCHANGE_BOUNDARY_TOLERANCE
    return EXCHANGE_BOUNDARY_TOLERANCE


def _internal_gap_limit(identity: _CacheIdentity) -> timedelta:
    if _is_crypto_identity(identity):
        return CRYPTO_INTERNAL_GAP_LIMIT
    if identity.instrument_id is None:
        return EXCHANGE_INTERNAL_GAP_LIMIT
    return EXCHANGE_INTERNAL_GAP_LIMIT


def _is_crypto_identity(identity: _CacheIdentity) -> bool:
    if identity.instrument_id is None:
        return False
    instrument = INSTRUMENT_BY_ID.get(identity.instrument_id)
    if instrument is None:
        raise UnsupportedCalendarMappingError(
            f"Unsupported calendar mapping for {identity.instrument_id}.",
            instrument_id=identity.instrument_id,
            retryable=False,
            recovery_action=(
                "Remove the instrument until catalog metadata is corrected."
            ),
        )
    return instrument.vehicle_type == "cryptoasset"


def _display_name_for_identity(identity: _CacheIdentity, fallback: str) -> str:
    if identity.instrument_id is None:
        return fallback
    instrument = INSTRUMENT_BY_ID.get(identity.instrument_id)
    return fallback if instrument is None else instrument.short_name


def _provider_end_date(end: object) -> str:
    return (pd.Timestamp(str(end)) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")


def _trim_to_requested_range(
    prices: pd.DataFrame,
    *,
    start: object,
    end: object,
) -> pd.DataFrame:
    start_timestamp = pd.Timestamp(str(start))
    end_timestamp = pd.Timestamp(str(end))
    trimmed = prices.loc[
        (prices.index >= start_timestamp) & (prices.index <= end_timestamp)
    ]
    if trimmed.empty:
        raise DataValidationError("Provider data did not contain requested dates.")
    return trimmed


def _trim_to_effective_range(
    prices: pd.DataFrame,
    coverage: CoverageReport,
) -> pd.DataFrame:
    effective_start = pd.Timestamp(coverage.effective_start_date)
    effective_end = pd.Timestamp(coverage.effective_end_date)
    trimmed = prices.loc[
        (prices.index >= effective_start) & (prices.index <= effective_end)
    ]
    if trimmed.empty:
        raise NoCommonEffectiveRangeError(
            "No common effective market-observation range is available.",
            effective_start_date=coverage.effective_start_date,
            effective_end_date=coverage.effective_end_date,
            retryable=False,
            recovery_action="Change the date range or remove a limiting instrument.",
        )
    return trimmed


def _normalized_cache_symbols(symbols: list[str]) -> list[str]:
    return sorted(symbol.strip() for symbol in symbols if symbol.strip())


def _is_historical_closed_range(end: object) -> bool:
    end_date = pd.Timestamp(str(end)).date()
    closed_before = _utc_datetime().date() - HISTORICAL_RANGE_GRACE
    return end_date <= closed_before


def _is_within_recent_cache_ttl(retrieved_at: str) -> bool:
    retrieved = _parse_utc_timestamp(retrieved_at)
    return _utc_datetime() - retrieved <= RECENT_CACHE_TTL


def _parse_utc_timestamp(value: str) -> datetime:
    timestamp = value.replace("Z", "+00:00")
    parsed = datetime.fromisoformat(timestamp)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)


def _cache_paths(
    symbols: list[str],
    *,
    start: object,
    end: object,
    cache_root: Path,
) -> tuple[Path, Path]:
    cache_key = build_cache_key(
        symbols,
        start,
        end,
        interval=DATA_INTERVAL,
        provider=DATA_PROVIDER,
        price_policy_version=PRICE_POLICY_VERSION,
        price_field=PRICE_FIELD,
        adjustment_basis=ADJUSTMENT_BASIS,
    )
    raw_path = get_cache_dir("raw", cache_root) / cache_key
    processed_path = get_cache_dir("processed", cache_root) / cache_key
    return raw_path, processed_path


def resolve_request_identifiers(request: BacktestRequest) -> ResolvedIdentifiers:
    """Resolve a request into legacy-symbol or instrument-ID mode."""
    symbols = list(request.symbols or [])
    instrument_ids = list(request.instrument_ids or [])
    has_symbols = len(symbols) > 0
    has_instruments = len(instrument_ids) > 0

    if has_symbols and has_instruments:
        raise MixedIdentifierModesError(
            "Use either symbols or instrument_ids, not both."
        )
    if not has_symbols and not has_instruments:
        raise MixedIdentifierModesError("Provide either symbols or instrument_ids.")

    if has_symbols:
        return _resolve_legacy_identifiers(request, symbols)
    return _resolve_instrument_identifiers(request, instrument_ids)


def _resolve_legacy_identifiers(
    request: BacktestRequest,
    symbols: list[str],
) -> ResolvedIdentifiers:
    if request.benchmark_instrument_id is not None:
        raise InvalidAuxiliaryInstrumentError(
            "benchmark_instrument_id cannot be used with legacy symbol requests."
        )
    if set(request.weights) != set(symbols):
        raise InvalidInstrumentWeightsError(
            "Weights must be provided for exactly the selected symbols."
        )
    unknown = [symbol for symbol in symbols if symbol not in DEFAULT_ASSET_CATALOG]
    if unknown:
        raise InvalidInstrumentWeightsError(
            "Unsupported legacy symbols: " + ", ".join(unknown)
        )
    benchmark = request.benchmark_symbol
    provider_symbols = list(symbols)
    if benchmark is not None:
        if benchmark not in DEFAULT_ASSET_CATALOG:
            raise InvalidAuxiliaryInstrumentError(
                "benchmark_symbol must be one of the supported assets."
            )
        if benchmark not in provider_symbols:
            provider_symbols.append(benchmark)
    return ResolvedIdentifiers(
        mode="legacy",
        requested_ids=list(symbols),
        provider_symbols=provider_symbols,
        provider_to_result={symbol: symbol for symbol in provider_symbols},
        instrument_mappings=[],
        benchmark_id=benchmark,
    )


def _resolve_instrument_identifiers(
    request: BacktestRequest,
    instrument_ids: list[str],
) -> ResolvedIdentifiers:
    if request.benchmark_symbol is not None:
        raise InvalidAuxiliaryInstrumentError(
            "benchmark_symbol cannot be used with instrument_id requests."
        )
    unknown = [item for item in instrument_ids if item not in INSTRUMENT_BY_ID]
    if unknown:
        raise UnknownInstrumentError("Unknown instrument IDs: " + ", ".join(unknown))
    if set(request.weights) != set(instrument_ids):
        raise InvalidInstrumentWeightsError(
            "Weights must be keyed by exactly the selected instrument IDs."
        )

    all_ids = list(instrument_ids)
    benchmark = request.benchmark_instrument_id
    if benchmark is not None:
        if benchmark not in INSTRUMENT_BY_ID:
            raise UnknownInstrumentError(f"Unknown benchmark instrument: {benchmark}")
        if not INSTRUMENT_BY_ID[benchmark].available_as_benchmark:
            raise InvalidAuxiliaryInstrumentError(
                "Benchmark instrument is not marked benchmark-eligible."
            )
        if benchmark not in all_ids:
            all_ids.append(benchmark)

    mappings: list[InstrumentResolution] = []
    provider_symbols: list[str] = []
    provider_to_result: dict[str, str] = {}
    for instrument_id in all_ids:
        try:
            mapping = resolve_instrument_for_simulation(instrument_id)
        except (KeyError, ValueError) as exc:
            raise InstrumentHistoryUnavailableError(
                f"Instrument cannot be simulated with exact history: {instrument_id}"
            ) from exc
        if mapping.provider_symbol not in provider_symbols:
            provider_symbols.append(mapping.provider_symbol)
        provider_to_result[mapping.provider_symbol] = instrument_id
        mappings.append(mapping)

    return ResolvedIdentifiers(
        mode="instrument",
        requested_ids=list(instrument_ids),
        provider_symbols=provider_symbols,
        provider_to_result=provider_to_result,
        instrument_mappings=mappings,
        benchmark_id=benchmark,
    )


def resolve_defensive_asset(
    request: BacktestRequest,
    *,
    cash_like_asset: str | None,
    defensive_instrument_id: str | None,
) -> str | None:
    """Resolve a strategy defensive asset for the request identifier mode."""
    identifiers = resolve_request_identifiers(request)
    if identifiers.mode == "legacy":
        if defensive_instrument_id is not None:
            raise InvalidAuxiliaryInstrumentError(
                "defensive_instrument_id cannot be used with legacy symbols."
            )
        return cash_like_asset
    if cash_like_asset is not None:
        raise InvalidAuxiliaryInstrumentError(
            "cash_like_asset cannot be used with instrument_id requests."
        )
    if defensive_instrument_id is None:
        return None
    if defensive_instrument_id not in INSTRUMENT_BY_ID:
        raise UnknownInstrumentError(
            f"Unknown defensive instrument: {defensive_instrument_id}"
        )
    instrument = INSTRUMENT_BY_ID[defensive_instrument_id]
    if not instrument.available_as_defensive_asset:
        raise InvalidAuxiliaryInstrumentError(
            "Defensive instrument is not marked defensive-eligible."
        )
    if defensive_instrument_id not in identifiers.requested_ids:
        raise InvalidAuxiliaryInstrumentError(
            "Defensive instrument must be part of the selected portfolio."
        )
    return defensive_instrument_id


def _rename_provider_columns(
    prices: pd.DataFrame,
    identifiers: ResolvedIdentifiers,
) -> pd.DataFrame:
    if identifiers.mode == "legacy":
        return prices
    renamed = prices.rename(columns=identifiers.provider_to_result)
    return _require_symbols(renamed, list(identifiers.provider_to_result.values()))


def _require_symbols(prices: pd.DataFrame, symbols: list[str]) -> pd.DataFrame:
    missing = [symbol for symbol in symbols if symbol not in prices.columns]
    if missing:
        raise DataValidationError(
            "Price data is missing requested symbols: " + ", ".join(missing)
        )
    return prices.reindex(columns=symbols)


def _metadata(
    *,
    requested_mode: DataMode,
    actual_source: ActualDataSource,
    provider: str | None,
    cache_hit: bool,
    prices: pd.DataFrame,
    symbols: list[str],
    start: object,
    end: object,
    warnings: list[str],
    identifiers: ResolvedIdentifiers,
    cache_metadata: CacheMetadata,
    coverage: CoverageReport,
    retrieved_at: str | None = None,
) -> DataSourceMetadata:
    reporting_currency = _default_reporting_currency(identifiers)
    return DataSourceMetadata(
        requested_mode=requested_mode,
        actual_source=actual_source,
        provider=provider,
        cache_hit=cache_hit,
        retrieved_at=retrieved_at or _utc_now(),
        requested_symbols=symbols,
        returned_symbols=[str(column) for column in prices.columns],
        requested_instrument_ids=(
            identifiers.requested_ids if identifiers.mode == "instrument" else []
        ),
        returned_instrument_ids=(
            [str(column) for column in prices.columns]
            if identifiers.mode == "instrument"
            else []
        ),
        instrument_mappings=identifiers.instrument_mappings,
        reporting_currency=reporting_currency,
        native_currencies={},
        fx_conversions=[],
        inflation=InflationMetadata(
            inflation_mode="none",
            fixed_annual_inflation_rate=None,
            inflation_policy_version=INFLATION_POLICY_VERSION,
            purchasing_power_reference_date=None,
        ),
        requested_start_date=str(start),
        requested_end_date=str(end),
        actual_start_date=cache_metadata.actual_start_date,
        actual_end_date=cache_metadata.actual_end_date,
        effective_start_date=coverage.effective_start_date,
        effective_end_date=coverage.effective_end_date,
        price_series_semantics=cache_metadata.price_series_semantics,
        price_policy_version=cache_metadata.price_policy_version,
        price_field=cache_metadata.price_field,
        adjustment_basis=cache_metadata.adjustment_basis,
        distributions_adjusted=cache_metadata.distributions_adjusted,
        splits_adjusted=cache_metadata.splits_adjusted,
        series_kind=cache_metadata.series_kind,
        financial_engine_version=FINANCIAL_ENGINE_VERSION,
        formula_spec_version=FORMULA_SPEC_VERSION,
        validation_policy=cache_metadata.validation_policy,
        alignment_policy=cache_metadata.alignment_policy,
        warnings=warnings,
    )


def _frame_boundary(prices: pd.DataFrame, boundary: str) -> str | None:
    if prices.empty:
        return None
    timestamp = prices.index[0] if boundary == "start" else prices.index[-1]
    return pd.Timestamp(timestamp).strftime("%Y-%m-%d")


def _utc_now() -> str:
    return _utc_datetime().replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _utc_datetime() -> datetime:
    return datetime.now(UTC)
