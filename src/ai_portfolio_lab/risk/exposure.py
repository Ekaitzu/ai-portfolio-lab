"""Approximate educational exposure metadata and aggregation."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal

import pandas as pd

from ai_portfolio_lab.domain import (
    DEFAULT_ASSET_CATALOG,
    EXPOSURE_BY_ID,
    INSTRUMENTS,
)

ExposureGroup = Literal["asset_class", "region", "style"]


@dataclass(frozen=True)
class AssetMetadata:
    """Approximate educational classification for an asset."""

    asset_class: str
    region: str
    style: str


DEFAULT_ASSET_METADATA: dict[str, AssetMetadata] = {
    symbol: AssetMetadata(
        asset_class=info.asset_class,
        region=info.region,
        style=info.style,
    )
    for symbol, info in DEFAULT_ASSET_CATALOG.items()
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


def _risk_asset_class(asset_class: str) -> str:
    if asset_class == "fixed_income" or asset_class == "cash_like":
        return "bonds"
    if asset_class == "real_asset":
        return "real asset"
    if asset_class == "cryptoasset":
        return "crypto"
    return asset_class


def _risk_region(region: str) -> str:
    return "US" if region == "United States" else region.lower()


DEFAULT_ASSET_METADATA.update(
    {
        instrument.id: AssetMetadata(
            asset_class=_risk_asset_class(
                EXPOSURE_BY_ID[instrument.exposure_id].asset_class
            ),
            region=_risk_region(
                EXPOSURE_BY_ID[instrument.exposure_id].geographic_scope
            ),
            style=EXPOSURE_BY_ID[instrument.exposure_id].subcategory,
        )
        for instrument in INSTRUMENTS
    }
)
