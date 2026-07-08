"""CSV cache helpers for raw and processed market data."""

import json
import os
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path
from typing import Literal
from uuid import uuid4

import pandas as pd

from ai_portfolio_lab.data.cleaning import clean_price_frame
from ai_portfolio_lab.engine_metadata import YFINANCE_ADJUSTED_CLOSE_POLICY

CacheKind = Literal["raw", "processed", "fx"]
DEFAULT_CACHE_ROOT = Path("data") / "cache"
CACHE_DIR_ENV_VAR = "AI_PORTFOLIO_LAB_CACHE_DIR"
CACHE_FORMAT_VERSION = 3


@dataclass(frozen=True)
class CacheSeriesMetadata:
    """Persistent metadata for one cached provider series."""

    requested_symbol: str
    provider_symbol: str
    instrument_id: str | None
    listing_id: str | None
    provider: str
    currency: str | None
    series_type: str
    actual_start_date: str | None
    actual_end_date: str | None
    observation_count: int


@dataclass(frozen=True)
class CacheMetadata:
    """Persistent metadata describing one cached market-data CSV."""

    format_version: int
    provider: str
    interval: str
    requested_symbols: list[str]
    requested_start_date: str
    requested_end_date: str
    actual_start_date: str | None
    actual_end_date: str | None
    retrieved_at: str
    price_series_semantics: str
    price_policy_version: str
    price_field: str
    adjustment_basis: str
    distributions_adjusted: bool
    splits_adjusted: bool
    series_kind: str
    validation_policy: str
    alignment_policy: str | None
    series: list[CacheSeriesMetadata]
    currency_policy_version: str | None = None
    numerator_currency: str | None = None
    denominator_currency: str | None = None
    quote_convention: str | None = None


def resolve_cache_root(root: Path | str | None = None) -> Path:
    """Resolve the application market-data cache root."""
    if root is not None:
        return Path(root)

    configured = os.environ.get(CACHE_DIR_ENV_VAR)
    if configured:
        return Path(configured)

    return DEFAULT_CACHE_ROOT


def get_cache_dir(
    kind: CacheKind,
    root: Path | str | None = None,
) -> Path:
    """Return the cache directory for raw or processed price data."""
    return resolve_cache_root(root) / kind


def build_cache_key(
    symbols: Iterable[str],
    start: object,
    end: object,
    interval: str = "1d",
    provider: str = "yfinance",
    price_policy_version: str = YFINANCE_ADJUSTED_CLOSE_POLICY.version,
    price_field: str = YFINANCE_ADJUSTED_CLOSE_POLICY.price_field,
    adjustment_basis: str = YFINANCE_ADJUSTED_CLOSE_POLICY.adjustment_basis,
    series_kind: str | None = None,
    currency_policy_version: str | None = None,
    extra_identity: Iterable[str] = (),
) -> str:
    """Build a stable CSV filename for a data request."""
    normalized_symbols = tuple(
        sorted(symbol.strip() for symbol in symbols if symbol.strip())
    )
    request = "|".join(
        [
            provider,
            ",".join(normalized_symbols),
            str(start),
            str(end),
            interval,
            price_policy_version,
            price_field,
            adjustment_basis,
            series_kind or "",
            currency_policy_version or "",
            "|".join(str(item) for item in extra_identity),
        ]
    )
    digest = sha256(request.encode("utf-8")).hexdigest()[:12]
    readable_symbols = "_".join(
        _safe_filename_part(symbol) for symbol in normalized_symbols
    )
    start_part = _safe_filename_part(str(start))
    end_part = _safe_filename_part(str(end))
    provider_part = _safe_filename_part(provider)
    return (
        f"{provider_part}_{readable_symbols}_{start_part}_{end_part}_"
        f"{interval}_{digest}.csv"
    )


def save_price_frame(prices: pd.DataFrame, path: Path) -> None:
    """Save a standard price frame as CSV."""
    cleaned = clean_price_frame(prices)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    try:
        cleaned.to_csv(temporary_path, index_label="date")
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)


def save_price_frame_with_metadata(
    prices: pd.DataFrame,
    path: Path,
    metadata: CacheMetadata,
) -> None:
    """Save a standard price frame and sidecar metadata using temp files."""
    cleaned = clean_price_frame(prices)
    path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path = get_cache_metadata_path(path)
    temporary_csv = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    temporary_metadata = metadata_path.with_name(
        f".{metadata_path.name}.{uuid4().hex}.tmp"
    )
    try:
        cleaned.to_csv(temporary_csv, index_label="date")
        temporary_metadata.write_text(
            json.dumps(asdict(metadata), indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        temporary_csv.replace(path)
        temporary_metadata.replace(metadata_path)
    finally:
        temporary_csv.unlink(missing_ok=True)
        temporary_metadata.unlink(missing_ok=True)


def load_price_frame(path: Path) -> pd.DataFrame:
    """Load a standard price frame from CSV."""
    loaded = pd.read_csv(path, index_col="date", parse_dates=["date"])
    loaded.index.name = "date"
    return clean_price_frame(loaded)


def get_cache_metadata_path(path: Path) -> Path:
    """Return the sidecar metadata path for a CSV cache path."""
    return path.with_name(f"{path.name}.json")


def load_cache_metadata(path: Path) -> CacheMetadata:
    """Load and structurally validate cache sidecar metadata."""
    raw = json.loads(get_cache_metadata_path(path).read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("Cache metadata must be a JSON object.")

    requested_symbols = raw.get("requested_symbols")
    if not isinstance(requested_symbols, list) or not all(
        isinstance(symbol, str) for symbol in requested_symbols
    ):
        raise ValueError("Cache metadata requested_symbols must be a string list.")
    raw_series = raw.get("series")
    if not isinstance(raw_series, list):
        raise ValueError("Cache metadata series must be a list.")

    metadata = CacheMetadata(
        format_version=_required_int(raw, "format_version"),
        provider=_required_string(raw, "provider"),
        interval=_required_string(raw, "interval"),
        requested_symbols=requested_symbols,
        requested_start_date=_required_string(raw, "requested_start_date"),
        requested_end_date=_required_string(raw, "requested_end_date"),
        actual_start_date=_optional_string(raw, "actual_start_date"),
        actual_end_date=_optional_string(raw, "actual_end_date"),
        retrieved_at=_required_string(raw, "retrieved_at"),
        price_series_semantics=_required_string(raw, "price_series_semantics"),
        price_policy_version=_required_string(raw, "price_policy_version"),
        price_field=_required_string(raw, "price_field"),
        adjustment_basis=_required_string(raw, "adjustment_basis"),
        distributions_adjusted=_required_bool(raw, "distributions_adjusted"),
        splits_adjusted=_required_bool(raw, "splits_adjusted"),
        series_kind=_required_string(raw, "series_kind"),
        validation_policy=_required_string(raw, "validation_policy"),
        alignment_policy=_optional_string(raw, "alignment_policy"),
        series=[_parse_series_metadata(item) for item in raw_series],
        currency_policy_version=_optional_string(raw, "currency_policy_version"),
        numerator_currency=_optional_string(raw, "numerator_currency"),
        denominator_currency=_optional_string(raw, "denominator_currency"),
        quote_convention=_optional_string(raw, "quote_convention"),
    )
    if metadata.format_version != CACHE_FORMAT_VERSION:
        raise ValueError("Cache metadata format version is not supported.")
    return metadata


def cache_exists(path: Path) -> bool:
    """Return whether a cache file exists."""
    return path.is_file()


def _required_string(raw: dict[str, object], key: str) -> str:
    value = raw.get(key)
    if not isinstance(value, str) or not value:
        raise ValueError(f"Cache metadata {key} must be a non-empty string.")
    return value


def _optional_string(raw: dict[str, object], key: str) -> str | None:
    value = raw.get(key)
    if value is None:
        return None
    if not isinstance(value, str) or not value:
        raise ValueError(f"Cache metadata {key} must be a string or null.")
    return value


def _required_int(raw: dict[str, object], key: str) -> int:
    value = raw.get(key)
    if not isinstance(value, int):
        raise ValueError(f"Cache metadata {key} must be an integer.")
    return value


def _required_bool(raw: dict[str, object], key: str) -> bool:
    value = raw.get(key)
    if not isinstance(value, bool):
        raise ValueError(f"Cache metadata {key} must be a boolean.")
    return value


def _parse_series_metadata(raw: object) -> CacheSeriesMetadata:
    if not isinstance(raw, dict):
        raise ValueError("Cache metadata series entries must be JSON objects.")
    return CacheSeriesMetadata(
        requested_symbol=_required_string(raw, "requested_symbol"),
        provider_symbol=_required_string(raw, "provider_symbol"),
        instrument_id=_optional_string(raw, "instrument_id"),
        listing_id=_optional_string(raw, "listing_id"),
        provider=_required_string(raw, "provider"),
        currency=_optional_string(raw, "currency"),
        series_type=_required_string(raw, "series_type"),
        actual_start_date=_optional_string(raw, "actual_start_date"),
        actual_end_date=_optional_string(raw, "actual_end_date"),
        observation_count=_required_int(raw, "observation_count"),
    )


def _safe_filename_part(value: str) -> str:
    safe = value.replace("/", "-").replace("\\", "-").replace(":", "-")
    safe = safe.replace(" ", "")
    return safe
