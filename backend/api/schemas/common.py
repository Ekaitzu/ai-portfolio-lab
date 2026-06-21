"""Common API schemas."""

from typing import Literal

from pydantic import BaseModel, ConfigDict

DataMode = Literal["demo", "live", "cache"]
ActualDataSource = Literal["demo", "live", "cache"]


class ApiModel(BaseModel):
    """Base schema using strict assignment-friendly configuration."""

    model_config = ConfigDict(extra="forbid")


class HealthResponse(ApiModel):
    """API health response."""

    name: str
    version: str
    status: str


class AssetInfoResponse(ApiModel):
    """Human-readable selectable asset metadata."""

    symbol: str
    friendly_name: str
    asset_class: str
    region: str
    style: str
    purpose: str
    description: str
    risk_label: str


class AssetsResponse(ApiModel):
    """Selectable example assets response."""

    assets: list[str]
    asset_details: list[AssetInfoResponse]


class DataSourceResponse(ApiModel):
    """Public metadata describing where analytics input data came from."""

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
