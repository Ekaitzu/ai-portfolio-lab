"""Market data loaders isolated from the rest of the data engine."""

from collections.abc import Sequence
from pathlib import Path

import pandas as pd

from ai_portfolio_lab.data.cache import (
    DEFAULT_CACHE_ROOT,
    build_cache_key,
    cache_exists,
    get_cache_dir,
    load_price_frame,
    save_price_frame,
)
from ai_portfolio_lab.data.cleaning import (
    DataValidationError,
    align_price_frame,
    clean_price_frame,
)

DEFAULT_ASSETS: tuple[str, ...] = (
    "SPY",
    "QQQ",
    "GLD",
    "TLT",
    "SHY",
    "BTC-USD",
    "ETH-USD",
)


def download_price_history(
    symbols: str | Sequence[str],
    start: object,
    end: object,
    interval: str = "1d",
) -> pd.DataFrame:
    """Download adjusted historical prices from Yahoo Finance via yfinance."""
    import yfinance as yf  # type: ignore[import-untyped]

    normalized_symbols = _normalize_symbols(symbols)
    downloaded = yf.download(
        tickers=list(normalized_symbols),
        start=start,
        end=end,
        interval=interval,
        auto_adjust=False,
        progress=False,
        group_by="column",
        threads=True,
    )

    if not isinstance(downloaded, pd.DataFrame):
        raise DataValidationError("Downloaded price history is not a DataFrame.")

    price_frame = _extract_adjusted_price_frame(downloaded, normalized_symbols)
    return clean_price_frame(price_frame)


def load_price_history(
    symbols: str | Sequence[str] = DEFAULT_ASSETS,
    start: object = "2015-01-01",
    end: object | None = None,
    interval: str = "1d",
    *,
    use_cache: bool = True,
    cache_root: Path | str = DEFAULT_CACHE_ROOT,
) -> pd.DataFrame:
    """Load adjusted prices, using raw and processed CSV caches when available."""
    normalized_symbols = _normalize_symbols(symbols)
    raw_path = get_cache_dir("raw", cache_root) / build_cache_key(
        normalized_symbols,
        start,
        end,
        interval,
    )
    processed_path = get_cache_dir("processed", cache_root) / build_cache_key(
        normalized_symbols,
        start,
        end,
        interval,
    )

    if use_cache and cache_exists(processed_path):
        return load_price_frame(processed_path)

    if use_cache and cache_exists(raw_path):
        raw_prices = load_price_frame(raw_path)
    else:
        raw_prices = download_price_history(
            normalized_symbols,
            start=start,
            end=end,
            interval=interval,
        )
        if use_cache:
            save_price_frame(raw_prices, raw_path)

    processed_prices = align_price_frame(raw_prices)
    if use_cache:
        save_price_frame(processed_prices, processed_path)
    return processed_prices


def _normalize_symbols(symbols: str | Sequence[str]) -> tuple[str, ...]:
    if isinstance(symbols, str):
        symbols = (symbols,)

    normalized = tuple(symbol.strip() for symbol in symbols if symbol.strip())
    if not normalized:
        raise DataValidationError("At least one ticker symbol is required.")
    if len(set(normalized)) != len(normalized):
        raise DataValidationError("Ticker symbols must be unique.")
    return normalized


def _extract_adjusted_price_frame(
    downloaded: pd.DataFrame,
    symbols: tuple[str, ...],
) -> pd.DataFrame:
    if downloaded.empty:
        raise DataValidationError("Downloaded price history is empty.")

    if isinstance(downloaded.columns, pd.MultiIndex):
        selected = _extract_from_multi_index(downloaded, symbols)
    else:
        selected = _extract_from_single_index(downloaded, symbols)

    selected.index = downloaded.index
    selected.index.name = "date"
    selected = selected.reindex(columns=list(symbols))
    return selected


def _extract_from_multi_index(
    downloaded: pd.DataFrame,
    symbols: tuple[str, ...],
) -> pd.DataFrame:
    columns = downloaded.columns
    selected: pd.DataFrame | pd.Series
    if "Adj Close" in columns.get_level_values(0):
        selected = downloaded["Adj Close"]
    elif "Close" in columns.get_level_values(0):
        selected = downloaded["Close"]
    elif "Adj Close" in columns.get_level_values(1):
        selected = downloaded.xs("Adj Close", axis=1, level=1)
    elif "Close" in columns.get_level_values(1):
        selected = downloaded.xs("Close", axis=1, level=1)
    else:
        raise DataValidationError(
            "Downloaded price history does not contain adjusted or close prices."
        )

    if isinstance(selected, pd.Series):
        return selected.to_frame(name=symbols[0])
    return selected


def _extract_from_single_index(
    downloaded: pd.DataFrame,
    symbols: tuple[str, ...],
) -> pd.DataFrame:
    if len(symbols) != 1:
        raise DataValidationError(
            "Downloaded multi-symbol price history did not use MultiIndex columns."
        )

    field = _select_price_field(tuple(str(column) for column in downloaded.columns))
    selected = downloaded[[field]].rename(columns={field: symbols[0]})
    return selected


def _select_price_field(columns: tuple[str, ...]) -> str:
    if "Adj Close" in columns:
        return "Adj Close"
    if "Close" in columns:
        return "Close"
    raise DataValidationError(
        "Downloaded price history does not contain adjusted or close prices."
    )
