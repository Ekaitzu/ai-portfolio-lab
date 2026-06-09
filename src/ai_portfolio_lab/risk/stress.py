"""Simple deterministic stress scenarios for educational risk analysis."""

from collections.abc import Mapping
from dataclasses import dataclass

import pandas as pd

from ai_portfolio_lab.risk.exposure import (
    DEFAULT_ASSET_METADATA,
    AssetMetadata,
)


@dataclass(frozen=True)
class StressScenario:
    """A deterministic set of asset, class, style, or region shocks."""

    name: str
    description: str
    shocks: Mapping[str, float]


def get_default_stress_scenarios() -> tuple[StressScenario, ...]:
    """Return transparent example stress scenarios."""
    return (
        StressScenario(
            name="Equity crash",
            description=(
                "Large equity selloff with deeper technology and crypto stress."
            ),
            shocks={
                "equity": -0.40,
                "technology": -0.50,
                "crypto": -0.70,
                "gold": 0.10,
                "bonds": -0.15,
            },
        ),
        StressScenario(
            name="Crypto crash",
            description="Sharp crypto selloff with other assets mostly unchanged.",
            shocks={
                "BTC-USD": -0.70,
                "ETH-USD": -0.80,
                "crypto": -0.70,
            },
        ),
        StressScenario(
            name="Inflation/rates shock",
            description="Stocks and bonds fall while gold rises modestly.",
            shocks={
                "bonds": -0.20,
                "equity": -0.20,
                "gold": 0.05,
            },
        ),
        StressScenario(
            name="Defensive scenario",
            description="Stocks decline while bonds and gold rise.",
            shocks={
                "equity": -0.25,
                "bonds": 0.05,
                "gold": 0.10,
                "crypto": -0.30,
            },
        ),
    )


def run_stress_tests(
    weights: Mapping[str, float],
    scenarios: tuple[StressScenario, ...] | list[StressScenario],
    asset_metadata: Mapping[str, AssetMetadata] = DEFAULT_ASSET_METADATA,
) -> pd.DataFrame:
    """Apply scenario shocks to weights and return portfolio-level impacts."""
    normalized_weights = _normalize_weights(weights)
    rows: list[dict[str, object]] = []
    for scenario in scenarios:
        portfolio_impact = 0.0
        for asset, weight in normalized_weights.items():
            shock = _resolve_shock(asset, scenario, asset_metadata)
            portfolio_impact += weight * shock
        rows.append(
            {
                "scenario": scenario.name,
                "description": scenario.description,
                "portfolio_impact": float(portfolio_impact),
            }
        )
    return pd.DataFrame(rows)


def _resolve_shock(
    asset: str,
    scenario: StressScenario,
    asset_metadata: Mapping[str, AssetMetadata],
) -> float:
    shocks = dict(scenario.shocks)
    if asset in shocks:
        return float(shocks[asset])

    normalized_shocks = {
        str(key).lower(): float(value) for key, value in shocks.items()
    }
    metadata = asset_metadata.get(
        asset,
        AssetMetadata(asset_class="unknown", region="unknown", style="unknown"),
    )
    for key in (
        metadata.asset_class.lower(),
        metadata.style.lower(),
        metadata.region.lower(),
    ):
        if key in normalized_shocks:
            return normalized_shocks[key]
    return 0.0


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
