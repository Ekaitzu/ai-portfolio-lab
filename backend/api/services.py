"""Shared backend service helpers for API routes."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pandas as pd

from ai_portfolio_lab.backtesting import BacktestConfig, BacktestResult, run_backtest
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
from ai_portfolio_lab.data.loaders import download_price_history
from ai_portfolio_lab.domain import (
    DEFAULT_ASSET_CATALOG,
    INSTRUMENT_BY_ID,
    LEGACY_SYMBOL_TO_INSTRUMENT_ID,
    InstrumentResolution,
    get_historical_series,
    get_preferred_listing,
    resolve_instrument_for_simulation,
)
from backend.api.errors import (
    CacheCorruptError,
    CacheUnavailableError,
    ExternalDataError,
    HistoricalCoverageError,
    InstrumentHistoryUnavailableError,
    InvalidAuxiliaryInstrumentError,
    InvalidInstrumentWeightsError,
    MixedIdentifierModesError,
    ProviderDataUnusableError,
    UnknownInstrumentError,
)
from backend.api.schemas.backtest import BacktestRequest
from backend.api.schemas.common import ActualDataSource, DataMode

DATA_PROVIDER = "yfinance"
DATA_INTERVAL = "1d"
RECENT_CACHE_TTL = timedelta(hours=24)
HISTORICAL_RANGE_GRACE = timedelta(days=7)
RAW_PRICE_SERIES_SEMANTICS = "adjusted_close_real_market_observations"
PROCESSED_PRICE_SERIES_SEMANTICS = "portfolio_aligned_adjusted_close"
ADJUSTMENT_BASIS = "adjusted_close_when_available_else_close"
VALIDATION_POLICY = "real_market_data_v1"
ALIGNMENT_POLICY = "forward_fill_after_first_real_observation_on_union_dates"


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
    price_series_semantics: str
    adjustment_basis: str
    validation_policy: str
    alignment_policy: str | None
    warnings: list[str]
    requested_instrument_ids: list[str]
    returned_instrument_ids: list[str]
    instrument_mappings: list[InstrumentResolution]


@dataclass(frozen=True)
class PriceDataContext:
    """Loaded prices plus provenance metadata."""

    prices: pd.DataFrame
    data_source: DataSourceMetadata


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


@dataclass(frozen=True)
class SimulationContext:
    """Prepared inputs and result for endpoints built on a portfolio backtest."""

    prices: pd.DataFrame
    config: BacktestConfig
    result: BacktestResult
    used_demo_data: bool
    data_source: DataSourceMetadata


def load_price_data_for_request(request: BacktestRequest) -> PriceDataContext:
    """Load cleaned prices and provenance for an API request."""
    identifiers = resolve_request_identifiers(request)
    return _load_live_or_cached_prices(request, identifiers)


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
    return SimulationContext(
        prices=price_context.prices,
        config=config,
        result=result,
        used_demo_data=False,
        data_source=price_context.data_source,
    )


def _load_live_or_cached_prices(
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
            processed_cache.prices,
            processed_cache.metadata,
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
        processed_prices = align_price_frame(raw_cache.prices)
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
            source_prices=raw_cache.prices,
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
            warnings,
        )

    if request.data_mode == "cache_only":
        raise CacheUnavailableError(
            "No saved market data is available for the requested symbols and date "
            "range. Use automatic or live market data to populate the cache."
        )

    retrieved_at = _utc_now()
    try:
        downloaded_prices = download_price_history(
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
        _validate_requested_coverage(
            downloaded_prices,
            symbols=symbols,
            identifiers=identifiers,
            start=request.start_date,
            end=request.end_date,
        )
        processed_prices = align_price_frame(downloaded_prices)
        processed_prices = _require_symbols(processed_prices, symbols)
    except DataValidationError as exc:
        raise ProviderDataUnusableError(
            "Live market data from yfinance was incomplete or invalid for the "
            "requested symbols. Retry real market data later or use saved market "
            "data only if a verified cache exists."
        ) from exc
    except HistoricalCoverageError:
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
            warnings=warnings,
            identifiers=identifiers,
        ),
    )


def _price_context_from_cache(
    request: BacktestRequest,
    identifiers: ResolvedIdentifiers,
    prices: pd.DataFrame,
    cache_metadata: CacheMetadata,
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
            warnings=warnings,
            identifiers=identifiers,
        ),
    )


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
        _validate_cached_coverage(metadata, request)
        return CachedPriceFrame(prices=prices, metadata=metadata)
    except Exception as exc:
        message = (
            f"Saved {description} market data could not be read for the requested "
            "symbols and date range."
        )
        if request.data_mode == "cache_only":
            raise CacheCorruptError(message) from exc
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
        adjustment_basis=ADJUSTMENT_BASIS,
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
        raise ValueError("Cache provider does not match this request.")
    if metadata.interval != DATA_INTERVAL:
        raise ValueError("Cache interval does not match this request.")
    if metadata.requested_symbols != _normalized_cache_symbols(symbols):
        raise ValueError("Cache symbols do not match this request.")
    if metadata.requested_start_date != str(start):
        raise ValueError("Cache start date does not match this request.")
    if metadata.requested_end_date != str(end):
        raise ValueError("Cache end date does not match this request.")
    if metadata.price_series_semantics not in {
        RAW_PRICE_SERIES_SEMANTICS,
        PROCESSED_PRICE_SERIES_SEMANTICS,
    }:
        raise ValueError("Cache price-series semantics are unsupported.")
    if metadata.adjustment_basis != ADJUSTMENT_BASIS:
        raise ValueError("Cache adjustment basis does not match this policy.")
    if metadata.validation_policy != VALIDATION_POLICY:
        raise ValueError("Cache validation policy does not match this application.")
    _parse_utc_timestamp(metadata.retrieved_at)
    if metadata.actual_start_date is None or metadata.actual_end_date is None:
        raise ValueError("Cache metadata is missing actual date boundaries.")
    _validate_cache_series_metadata(metadata, symbols=symbols, identifiers=identifiers)


def _validate_cache_frame_matches_metadata(
    prices: pd.DataFrame,
    metadata: CacheMetadata,
) -> None:
    if _frame_boundary(prices, "start") != metadata.actual_start_date:
        raise ValueError("Cache actual start date does not match the CSV.")
    if _frame_boundary(prices, "end") != metadata.actual_end_date:
        raise ValueError("Cache actual end date does not match the CSV.")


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
        raise ValueError("Cache series metadata does not match requested symbols.")
    for symbol in symbols:
        expected = _cache_identity_for_symbol(symbol, identifiers)
        row = by_symbol[symbol]
        if row.requested_symbol != symbol:
            raise ValueError("Cache requested-symbol metadata does not match.")
        if row.provider != DATA_PROVIDER:
            raise ValueError("Cache provider metadata does not match.")
        if row.instrument_id != expected.instrument_id:
            raise ValueError("Cache instrument identity does not match.")
        if row.listing_id != expected.listing_id:
            raise ValueError("Cache listing identity does not match.")
        if row.currency != expected.currency:
            raise ValueError("Cache currency metadata does not match.")
        if row.series_type != expected.series_type:
            raise ValueError("Cache series type metadata does not match.")
        if row.series_type != "exact_market_price":
            raise ValueError("Cache series is not exact market-price history.")
        if row.instrument_id is None or row.listing_id is None or row.currency is None:
            raise ValueError("Cache metadata cannot prove exact instrument identity.")


def _validate_cached_coverage(
    metadata: CacheMetadata,
    request: BacktestRequest,
) -> None:
    for row in metadata.series:
        _raise_if_bounds_do_not_cover(
            label=row.instrument_id or row.provider_symbol,
            first_observation=row.actual_start_date,
            last_observation=row.actual_end_date,
            start=request.start_date,
            end=request.end_date,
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
) -> None:
    for symbol in symbols:
        identity = _cache_identity_for_symbol(symbol, identifiers)
        label = identity.instrument_id or symbol
        first_observation, last_observation = _symbol_observation_boundaries(
            prices,
            symbol,
        )
        _raise_if_bounds_do_not_cover(
            label=label,
            first_observation=first_observation,
            last_observation=last_observation,
            start=start,
            end=end,
        )


def _raise_if_bounds_do_not_cover(
    *,
    label: str,
    first_observation: str | None,
    last_observation: str | None,
    start: object,
    end: object,
) -> None:
    if first_observation is None or last_observation is None:
        raise HistoricalCoverageError(
            f"Historical coverage unavailable for {label}. No valid real "
            "observations were returned for the requested range."
        )
    requested_start = pd.Timestamp(str(start))
    requested_end = pd.Timestamp(str(end))
    first = pd.Timestamp(first_observation)
    last = pd.Timestamp(last_observation)
    if first > requested_start or last < requested_end:
        raise HistoricalCoverageError(
            f"Historical coverage unavailable for {label}. First valid "
            f"observation: {first_observation}; last valid observation: "
            f"{last_observation}; requested range: {requested_start:%Y-%m-%d} "
            f"to {requested_end:%Y-%m-%d}."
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
                "Instrument cannot be simulated with exact history in v1.4: "
                f"{instrument_id}"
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
    retrieved_at: str | None = None,
) -> DataSourceMetadata:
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
        requested_start_date=str(start),
        requested_end_date=str(end),
        actual_start_date=cache_metadata.actual_start_date,
        actual_end_date=cache_metadata.actual_end_date,
        price_series_semantics=cache_metadata.price_series_semantics,
        adjustment_basis=cache_metadata.adjustment_basis,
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
