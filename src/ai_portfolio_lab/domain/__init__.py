"""Domain objects shared across AI Portfolio Lab."""

from ai_portfolio_lab.domain.assets import (
    DEFAULT_ASSET_CATALOG,
    DEFAULT_ASSETS,
    AssetInfo,
    get_default_asset_infos,
)
from ai_portfolio_lab.domain.portfolio import PortfolioAllocation

__all__ = [
    "DEFAULT_ASSET_CATALOG",
    "DEFAULT_ASSETS",
    "AssetInfo",
    "PortfolioAllocation",
    "get_default_asset_infos",
]
