"""Common API schemas."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

DataMode = Literal["auto", "live", "cache_only"]
ActualDataSource = Literal["live", "cache"]
ReportingCurrency = Literal["EUR", "USD", "GBP"]
InflationMode = Literal["none", "fixed_assumption"]


class ApiModel(BaseModel):
    """Base schema using strict assignment-friendly configuration."""

    model_config = ConfigDict(extra="forbid")


class HealthResponse(ApiModel):
    """API health response."""

    name: str
    version: str
    status: str
    financial_engine_version: str
    formula_spec_version: str
    price_policy_version: str
    currency_policy_version: str
    inflation_policy_version: str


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


class ExposureResponse(ApiModel):
    """Public exposure metadata."""

    id: str
    display_name: str
    short_description: str
    asset_class: str
    subcategory: str
    geographic_scope: str
    index_name: str | None
    is_core_exposure: bool


class InstrumentListingResponse(ApiModel):
    """Public market-listing metadata."""

    id: str
    exchange_name: str
    exchange_code: str | None
    ticker: str
    trading_currency: str
    data_provider: str
    data_provider_symbol: str
    is_preferred_data_listing: bool
    listing_verified_at: str | None
    verification_status: str
    source_note: str | None


class HistoricalSeriesResponse(ApiModel):
    """Public historical-series capability metadata."""

    series_type: str
    data_provider: str | None
    provider_symbol: str | None
    exact_instrument_history: bool
    proxy_explanation: str | None
    available_for_simulation: bool
    price_basis: str | None
    verified_at: str | None
    verification_status: str
    verification_method: str | None


class InstrumentInfoResponse(ApiModel):
    """Public real-instrument catalog record."""

    id: str
    exposure_id: str
    legal_name: str
    short_name: str
    isin: str | None
    vehicle_type: str
    provider_name: str
    domicile: str | None
    ucits: bool | None
    base_currency: str | None
    share_class_currency: str | None
    income_policy: str | None
    replication_method: str | None
    currency_hedged: bool | None
    ongoing_cost_percent: float | None
    inception_date: str | None
    official_product_url: str | None
    metadata_verified_at: str | None
    verification_status: str
    is_core_instrument: bool
    core_classification: str
    available_for_portfolio: bool
    available_as_benchmark: bool
    available_as_defensive_asset: bool
    exposure: ExposureResponse
    listings: list[InstrumentListingResponse]
    historical_series: HistoricalSeriesResponse


class InstrumentsResponse(ApiModel):
    """Filtered instrument catalog response."""

    instruments: list[InstrumentInfoResponse]


class AssetsResponse(ApiModel):
    """Selectable example assets response."""

    assets: list[str]
    asset_details: list[AssetInfoResponse]
    asset_details_by_instrument: list[InstrumentInfoResponse] = Field(
        default_factory=list
    )


class InstrumentMappingResponse(ApiModel):
    """Provider-series mapping used for an instrument-mode analytics response."""

    instrument_id: str
    listing_id: str | None
    provider: str
    provider_symbol: str
    currency: str | None = None
    series_type: str
    price_series_semantics: str | None = None
    price_policy_version: str | None = None
    price_field: str | None = None
    adjustment_basis: str | None = None
    distributions_adjusted: bool | None = None
    splits_adjusted: bool | None = None
    series_kind: str | None = None


class FxConversionResponse(ApiModel):
    """FX conversion metadata used by analytics input data."""

    source_currency: str
    reporting_currency: str
    provider: str | None
    provider_symbol: str | None
    numerator_currency: str | None
    denominator_currency: str | None
    quote_convention: str | None
    conversion_method: str
    inversion_applied: bool
    effective_start_date: str | None
    effective_end_date: str | None
    max_staleness_calendar_days: int
    currency_policy_version: str


class InflationProvenanceResponse(ApiModel):
    """Inflation policy metadata used by optional real outputs."""

    inflation_mode: InflationMode
    fixed_annual_inflation_rate: float | None
    inflation_policy_version: str
    purchasing_power_reference_date: str | None


class DataSourceResponse(ApiModel):
    """Public metadata describing where analytics input data came from."""

    requested_mode: DataMode
    actual_source: ActualDataSource
    provider: str | None
    cache_hit: bool
    retrieved_at: str
    requested_symbols: list[str]
    returned_symbols: list[str]
    requested_instrument_ids: list[str] = Field(default_factory=list)
    returned_instrument_ids: list[str] = Field(default_factory=list)
    instrument_mappings: list[InstrumentMappingResponse] = Field(default_factory=list)
    reporting_currency: ReportingCurrency
    native_currencies: dict[str, str] = Field(default_factory=dict)
    fx_conversions: list[FxConversionResponse] = Field(default_factory=list)
    currency_policy_version: str
    inflation: InflationProvenanceResponse
    requested_start_date: str
    requested_end_date: str
    actual_start_date: str | None
    actual_end_date: str | None
    effective_start_date: str | None
    effective_end_date: str | None
    price_series_semantics: str
    price_policy_version: str
    price_field: str
    adjustment_basis: str
    distributions_adjusted: bool
    splits_adjusted: bool
    series_kind: str
    financial_engine_version: str
    formula_spec_version: str
    validation_policy: str
    alignment_policy: str | None
    warnings: list[str]
