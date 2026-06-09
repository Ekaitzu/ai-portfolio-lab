"""Approximate educational exposure metadata and aggregation."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal

import pandas as pd

ExposureGroup = Literal["asset_class", "region", "style"]


@dataclass(frozen=True)
class AssetMetadata:
    """Approximate educational classification for an asset."""

    asset_class: str
    region: str
    style: str


DEFAULT_ASSET_METADATA: dict[str, AssetMetadata] = {
    "SPY": AssetMetadata(asset_class="equity", region="US", style="broad market"),
    "QQQ": AssetMetadata(asset_class="equity", region="US", style="technology"),
    "ACWI": AssetMetadata(asset_class="equity", region="global", style="broad market"),
    "URTH": AssetMetadata(asset_class="equity", region="global", style="broad market"),
    "GLD": AssetMetadata(asset_class="gold", region="global", style="commodity"),
    "TLT": AssetMetadata(asset_class="bonds", region="US", style="long duration"),
    "SHY": AssetMetadata(asset_class="bonds", region="US", style="short duration"),
    "BTC-USD": AssetMetadata(asset_class="crypto", region="global", style="bitcoin"),
    "ETH-USD": AssetMetadata(asset_class="crypto", region="global", style="ethereum"),
}


def aggregate_exposure(
    weights: Mapping[str, float],
    group_by: ExposureGroup = "asset_class",
    asset_metadata: Mapping[str, AssetMetadata] = DEFAULT_ASSET_METADATA,
) -> pd.DataFrame:
    """Aggregate portfolio weights by an approximate exposure category."""
    if group_by not in {"asset_class", "region", "style"}:
        raise ValueError("group_by must be asset_class, region, or style.")

    rows: dict[str, float] = {}
    for asset, weight in _normalize_weights(weights).items():
        metadata = asset_metadata.get(asset, _unknown_metadata())
        group = getattr(metadata, group_by)
        rows[group] = rows.get(group, 0.0) + weight

    frame = pd.DataFrame(
        {"group": list(rows.keys()), "weight": list(rows.values())}
    ).sort_values("weight", ascending=False, ignore_index=True)
    return frame


def calculate_concentration(weights: Mapping[str, float]) -> pd.DataFrame:
    """Return asset-level concentration sorted by descending weight."""
    normalized = _normalize_weights(weights)
    frame = pd.DataFrame(
        {"asset": list(normalized.keys()), "weight": list(normalized.values())}
    ).sort_values("weight", ascending=False, ignore_index=True)
    frame["cumulative_weight"] = frame["weight"].cumsum()
    return frame


def _normalize_weights(weights: Mapping[str, float]) -> dict[str, float]:
    if not weights:
        raise ValueError("Weights cannot be empty.")

    normalized: dict[str, float] = {}
    for asset, weight in weights.items():
        symbol = str(asset).strip()
        if not symbol:
            raise ValueError("Asset symbols cannot be empty.")
        weight_value = float(weight)
        if weight_value < 0:
            raise ValueError("Weights must be non-negative.")
        normalized[symbol] = weight_value
    return normalized


def _unknown_metadata() -> AssetMetadata:
    return AssetMetadata(asset_class="unknown", region="unknown", style="unknown")
