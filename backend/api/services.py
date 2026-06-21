"""Shared backend service helpers for API routes."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pandas as pd

from ai_portfolio_lab.backtesting import BacktestConfig, BacktestResult, run_backtest
from ai_portfolio_lab.data import make_demo_price_frame
from ai_portfolio_lab.data.cache import (
    CACHE_FORMAT_VERSION,
    CacheMetadata,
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
from backend.api.errors import (
    CacheCorruptError,
    CacheUnavailableError,
    ExternalDataError,
    ProviderDataUnusableError,
)
from backend.api.schemas.backtest import BacktestRequest
from backend.api.schemas.common import ActualDataSource, DataMode

DATA_PROVIDER = "yfinance"
DATA_INTERVAL = "1d"
RECENT_CACHE_TTL = timedelta(hours=24)
HISTORICAL_RANGE_GRACE = timedelta(days=7)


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
    warnings: list[str]


@dataclass(frozen=True)
class PriceDataContext:
    """Loaded prices plus provenance metadata."""

    prices: pd.DataFrame
    data_source: DataSourceMetadata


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
    symbols = _symbols_for_request(request)
    if request.data_mode == "demo":
        prices = make_demo_price_frame(
            symbols,
            start=request.start_date,
            end=request.end_date,
        )
        prices = _require_symbols(prices, symbols)
        return PriceDataContext(
            prices=prices,
            data_source=_metadata(
                requested_mode=request.data_mode,
                actual_source="demo",
                provider=None,
                cache_hit=False,
                prices=prices,
                symbols=symbols,
                start=request.start_date,
                end=request.end_date,
                warnings=[],
            ),
        )

    return _load_live_or_cached_prices(request, symbols)


def load_prices_for_request(request: BacktestRequest) -> pd.DataFrame:
    """Load cleaned prices for callers that only need the DataFrame."""
    return load_price_data_for_request(request).prices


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
    price_context = load_price_data_for_request(request)
    config = build_backtest_config(request)
    result = run_backtest(price_context.prices, config)
    return SimulationContext(
        prices=price_context.prices,
        config=config,
        result=result,
        used_demo_data=request.data_mode == "demo",
        data_source=price_context.data_source,
    )


def _load_live_or_cached_prices(
    request: BacktestRequest,
    symbols: list[str],
) -> PriceDataContext:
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
            symbols,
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
            start=request.start_date,
            end=request.end_date,
            retrieved_at=raw_cache.metadata.retrieved_at,
        )
        _try_save_cache(
            processed_prices,
            processed_path,
            processed_metadata,
            warnings,
        )
        return _price_context_from_cache(
            request,
            symbols,
            processed_prices,
            processed_metadata,
            warnings,
        )

    if request.data_mode == "cache":
        raise CacheUnavailableError(
            "No saved market data is available for the requested symbols and date "
            "range. Use live market data to populate the cache or switch to demo data."
        )

    retrieved_at = _utc_now()
    try:
        downloaded_prices = download_price_history(
            symbols,
            start=request.start_date,
            end=request.end_date,
            interval=DATA_INTERVAL,
        )
        downloaded_prices = _require_symbols(downloaded_prices, symbols)
        processed_prices = align_price_frame(downloaded_prices)
        processed_prices = _require_symbols(processed_prices, symbols)
    except DataValidationError as exc:
        raise ProviderDataUnusableError(
            "Live market data from yfinance was incomplete or invalid for the "
            "requested symbols. Retry live data later or choose demo data explicitly."
        ) from exc
    except Exception as exc:
        raise ExternalDataError(
            "Live market data could not be loaded from yfinance. Retry live data "
            "later or choose demo data explicitly."
        ) from exc

    raw_metadata = _cache_metadata_for_prices(
        downloaded_prices,
        symbols=symbols,
        start=request.start_date,
        end=request.end_date,
        retrieved_at=retrieved_at,
    )
    processed_metadata = _cache_metadata_for_prices(
        processed_prices,
        symbols=symbols,
        start=request.start_date,
        end=request.end_date,
        retrieved_at=retrieved_at,
    )
    _try_save_cache(downloaded_prices, raw_path, raw_metadata, warnings)
    _try_save_cache(processed_prices, processed_path, processed_metadata, warnings)
    return PriceDataContext(
        prices=processed_prices,
        data_source=_metadata(
            requested_mode=request.data_mode,
            actual_source="live",
            provider=DATA_PROVIDER,
            cache_hit=False,
            prices=processed_prices,
            symbols=symbols,
            start=request.start_date,
            end=request.end_date,
            retrieved_at=retrieved_at,
            warnings=warnings,
        ),
    )


def _price_context_from_cache(
    request: BacktestRequest,
    symbols: list[str],
    prices: pd.DataFrame,
    cache_metadata: CacheMetadata,
    warnings: list[str],
) -> PriceDataContext:
    return PriceDataContext(
        prices=prices,
        data_source=_metadata(
            requested_mode=request.data_mode,
            actual_source="cache",
            provider=cache_metadata.provider,
            cache_hit=True,
            prices=prices,
            symbols=symbols,
            start=request.start_date,
            end=request.end_date,
            retrieved_at=cache_metadata.retrieved_at,
            warnings=warnings,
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
            start=request.start_date,
            end=request.end_date,
        )
        prices = _require_symbols(load_price_frame(path), symbols)
        _validate_cache_frame_matches_metadata(prices, metadata)
        return CachedPriceFrame(prices=prices, metadata=metadata)
    except Exception as exc:
        message = (
            f"Saved {description} market data could not be read for the requested "
            "symbols and date range."
        )
        if request.data_mode == "cache":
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
    if request.data_mode == "cache":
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
    start: object,
    end: object,
    retrieved_at: str,
) -> CacheMetadata:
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
    )


def _validate_cache_metadata(
    metadata: CacheMetadata,
    *,
    symbols: list[str],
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
    _parse_utc_timestamp(metadata.retrieved_at)
    if metadata.actual_start_date is None or metadata.actual_end_date is None:
        raise ValueError("Cache metadata is missing actual date boundaries.")


def _validate_cache_frame_matches_metadata(
    prices: pd.DataFrame,
    metadata: CacheMetadata,
) -> None:
    if _frame_boundary(prices, "start") != metadata.actual_start_date:
        raise ValueError("Cache actual start date does not match the CSV.")
    if _frame_boundary(prices, "end") != metadata.actual_end_date:
        raise ValueError("Cache actual end date does not match the CSV.")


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


def _symbols_for_request(request: BacktestRequest) -> list[str]:
    symbols = list(request.symbols)
    if request.benchmark_symbol is not None and request.benchmark_symbol not in symbols:
        symbols.append(request.benchmark_symbol)
    return symbols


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
        requested_start_date=str(start),
        requested_end_date=str(end),
        actual_start_date=_frame_boundary(prices, "start"),
        actual_end_date=_frame_boundary(prices, "end"),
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
