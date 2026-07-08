"""Market data loaders isolated from the rest of the data engine."""

from collections.abc import Sequence

import pandas as pd

from ai_portfolio_lab.data.cleaning import (
    DataValidationError,
    align_price_frame,
    clean_price_frame,
)
from ai_portfolio_lab.domain import DEFAULT_ASSETS as DEFAULT_ASSETS
from ai_portfolio_lab.engine_metadata import YFINANCE_ADJUSTED_CLOSE_POLICY


class AdjustedPriceUnavailableError(DataValidationError):
    """Raised when the required provider-adjusted price field is unavailable."""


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


def download_fx_history(
    provider_symbol: str,
    start: object,
    end: object,
    interval: str = "1d",
) -> pd.DataFrame:
    """Download raw FX close rates from Yahoo Finance via yfinance."""
    import yfinance as yf

    symbol = provider_symbol.strip()
    if not symbol:
        raise DataValidationError("FX provider symbol cannot be blank.")

    downloaded = yf.download(
        tickers=[symbol],
        start=start,
        end=end,
        interval=interval,
        auto_adjust=False,
        progress=False,
        group_by="column",
        threads=True,
    )
    if not isinstance(downloaded, pd.DataFrame):
        raise DataValidationError("Downloaded FX history is not a DataFrame.")
    if downloaded.empty:
        raise DataValidationError("Downloaded FX history is empty.")

    price_frame = _extract_close_price_frame(downloaded, symbol)
    return clean_price_frame(price_frame)


def load_price_history(
    symbols: str | Sequence[str] = DEFAULT_ASSETS,
    start: object = "2015-01-01",
    end: object | None = None,
    interval: str = "1d",
    *,
    use_cache: bool = True,
    cache_root: object | None = None,
) -> pd.DataFrame:
    """Load adjusted prices directly from the configured market-data provider.

    ``use_cache`` and ``cache_root`` are retained for backward-compatible call
    signatures. The legacy package-level CSV cache is intentionally bypassed
    because it does not carry the strict provenance metadata required by the web
    API. Metadata-backed caching lives in ``backend.api.services``.
    """
    normalized_symbols = _normalize_symbols(symbols)
    _ = use_cache, cache_root
    raw_prices = download_price_history(
        normalized_symbols,
        start=start,
        end=end,
        interval=interval,
    )
    return align_price_frame(raw_prices)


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
    field = YFINANCE_ADJUSTED_CLOSE_POLICY.price_field
    if field in columns.get_level_values(0):
        selected = downloaded[field]
    elif field in columns.get_level_values(1):
        selected = downloaded.xs(field, axis=1, level=1)
    else:
        raise AdjustedPriceUnavailableError(
            "Downloaded price history does not contain the required adjusted "
            f"price field: {field}."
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
    field = YFINANCE_ADJUSTED_CLOSE_POLICY.price_field
    if field in columns:
        return field
    raise AdjustedPriceUnavailableError(
        "Downloaded price history does not contain the required adjusted "
        f"price field: {field}."
    )


def _extract_close_price_frame(downloaded: pd.DataFrame, symbol: str) -> pd.DataFrame:
    field = "Close"
    if isinstance(downloaded.columns, pd.MultiIndex):
        columns = downloaded.columns
        selected: pd.DataFrame | pd.Series
        if field in columns.get_level_values(0):
            selected = downloaded[field]
        elif field in columns.get_level_values(1):
            selected = downloaded.xs(field, axis=1, level=1)
        else:
            raise DataValidationError("Downloaded FX history lacks Close prices.")
        if isinstance(selected, pd.DataFrame):
            if symbol in selected:
                selected = selected[symbol]
            elif len(selected.columns) == 1:
                selected = selected.iloc[:, 0]
            else:
                raise DataValidationError("Downloaded FX Close data is ambiguous.")
        frame = selected.to_frame(name=symbol)
    else:
        if field not in downloaded.columns:
            raise DataValidationError("Downloaded FX history lacks Close prices.")
        frame = downloaded[[field]].rename(columns={field: symbol})
    frame.index = downloaded.index
    frame.index.name = "date"
    return frame
