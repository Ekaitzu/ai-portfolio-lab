"""CSV cache helpers for raw and processed market data."""

from collections.abc import Iterable
from hashlib import sha256
from pathlib import Path
from typing import Literal

import pandas as pd

from ai_portfolio_lab.data.cleaning import clean_price_frame

CacheKind = Literal["raw", "processed"]
DEFAULT_CACHE_ROOT = Path("data") / "cache"


def get_cache_dir(
    kind: CacheKind,
    root: Path | str = DEFAULT_CACHE_ROOT,
) -> Path:
    """Return the cache directory for raw or processed price data."""
    return Path(root) / kind


def build_cache_key(
    symbols: Iterable[str],
    start: object,
    end: object,
    interval: str = "1d",
) -> str:
    """Build a stable CSV filename for a data request."""
    normalized_symbols = tuple(symbol.strip() for symbol in symbols if symbol.strip())
    request = "|".join(
        [
            ",".join(normalized_symbols),
            str(start),
            str(end),
            interval,
        ]
    )
    digest = sha256(request.encode("utf-8")).hexdigest()[:12]
    readable_symbols = "_".join(
        _safe_filename_part(symbol) for symbol in normalized_symbols
    )
    start_part = _safe_filename_part(str(start))
    end_part = _safe_filename_part(str(end))
    return f"{readable_symbols}_{start_part}_{end_part}_{interval}_{digest}.csv"


def save_price_frame(prices: pd.DataFrame, path: Path) -> None:
    """Save a standard price frame as CSV."""
    cleaned = clean_price_frame(prices)
    path.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(path, index_label="date")


def load_price_frame(path: Path) -> pd.DataFrame:
    """Load a standard price frame from CSV."""
    loaded = pd.read_csv(path, index_col="date", parse_dates=["date"])
    loaded.index.name = "date"
    return clean_price_frame(loaded)


def cache_exists(path: Path) -> bool:
    """Return whether a cache file exists."""
    return path.is_file()


def _safe_filename_part(value: str) -> str:
    safe = value.replace("/", "-").replace("\\", "-").replace(":", "-")
    safe = safe.replace(" ", "")
    return safe
