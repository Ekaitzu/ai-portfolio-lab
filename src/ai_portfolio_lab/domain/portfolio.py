"""Portfolio domain objects and validation helpers."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

import pandas as pd

WEIGHT_TOLERANCE = 1e-6


@dataclass(frozen=True)
class PortfolioAllocation:
    """Target portfolio weights for a long-only fractional-share portfolio."""

    weights: Mapping[str, float]

    def __post_init__(self) -> None:
        normalized = {
            str(asset).strip(): float(weight)
            for asset, weight in self.weights.items()
            if str(asset).strip()
        }
        if not normalized:
            raise ValueError("Portfolio allocation must contain at least one asset.")
        if len(normalized) != len(self.weights):
            raise ValueError("Portfolio allocation contains an empty asset symbol.")
        if any(weight < 0 for weight in normalized.values()):
            raise ValueError("Portfolio weights must be non-negative.")

        total_weight = sum(normalized.values())
        if abs(total_weight - 1.0) > WEIGHT_TOLERANCE:
            raise ValueError("Portfolio weights must sum to 1.0.")

        object.__setattr__(self, "weights", normalized)

    @property
    def assets(self) -> tuple[str, ...]:
        """Return assets in deterministic allocation order."""
        return tuple(self.weights)

    def as_series(self) -> pd.Series:
        """Return weights as a float Series indexed by asset."""
        return pd.Series(self.weights, dtype=float)

    def validate_assets_exist(self, columns: Iterable[object]) -> None:
        """Validate that every allocation asset exists in the provided columns."""
        available_assets = {str(column) for column in columns}
        missing_assets = [
            asset for asset in self.assets if asset not in available_assets
        ]
        if missing_assets:
            missing = ", ".join(missing_assets)
            raise ValueError(
                f"Portfolio assets are missing from price data: {missing}."
            )
