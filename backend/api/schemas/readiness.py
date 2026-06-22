"""Market-data readiness API schemas."""

from typing import Literal

from pydantic import Field, field_validator

from backend.api.schemas.backtest import BacktestRequest
from backend.api.schemas.common import ApiModel

FetchPolicy = Literal["check_only", "fetch_if_needed"]
ReadinessStatus = Literal[
    "ready_cached",
    "ready_fetched",
    "fetch_required",
    "provider_unavailable",
    "insufficient_coverage",
    "invalid_series",
    "unsupported_instrument",
    "cache_only_miss",
    "cache_rejected",
]


class DataReadinessRequest(BacktestRequest):
    """Request body for checking portfolio market-data readiness."""

    fetch_policy: FetchPolicy = "check_only"
    defensive_instrument_id: str | None = None

    @field_validator("defensive_instrument_id")
    @classmethod
    def normalize_defensive_instrument_id(cls, value: str | None) -> str | None:
        """Trim optional defensive instrument ID."""
        if value is None:
            return None
        normalized = value.strip()
        return normalized or None


class DataReadinessRecord(ApiModel):
    """Readiness status for one required exact market-data series."""

    instrument_id: str
    display_name: str
    provider: str | None
    provider_symbol: str | None
    listing_id: str | None
    cache_status: str
    cache_freshness: str
    requested_start_date: str
    requested_end_date: str
    available_start_date: str | None
    available_end_date: str | None
    effective_start_date: str | None
    effective_end_date: str | None
    earliest_observation: str | None
    latest_observation: str | None
    observation_count: int
    currency: str | None
    series_type: str | None
    adjustment_basis: str
    readiness_status: ReadinessStatus
    validation_message: str
    retryable: bool
    recovery_action: str | None


class DataReadinessResponse(ApiModel):
    """Portfolio-level market-data readiness response."""

    ready: bool
    status: str
    requested_start_date: str
    requested_end_date: str
    effective_start_date: str | None
    effective_end_date: str | None
    limiting_instrument_id: str | None
    records: list[DataReadinessRecord] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
