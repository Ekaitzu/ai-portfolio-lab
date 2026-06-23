"""Risk API schemas."""

from pydantic import Field

from backend.api.schemas.backtest import BacktestRequest, TimeSeriesPoint
from backend.api.schemas.common import ApiModel, DataMode, DataSourceResponse


class RiskRequest(BacktestRequest):
    """Request body for web risk analysis."""

    rolling_window: int = Field(default=63, gt=1)
    top_n_periods: int = Field(default=5, gt=0)


class DrawdownPeriodResponse(ApiModel):
    """Serialized drawdown period."""

    start: str
    trough: str
    recovery: str | None
    depth: float
    duration_days: int
    decline_duration_days: int
    decline_duration_observations: int
    recovery_duration_days: int | None
    recovery_duration_observations: int | None
    total_underwater_days: int
    total_underwater_observations: int
    ongoing: bool
    recovered: bool


class PeriodReturnResponse(ApiModel):
    """Serialized worst-period return."""

    period: str
    value: float


class StressTestResponse(ApiModel):
    """Serialized stress-test row."""

    scenario: str
    description: str
    portfolio_impact: float


class ExposureResponse(ApiModel):
    """Serialized exposure aggregation row."""

    group: str
    weight: float


class ConcentrationResponse(ApiModel):
    """Serialized concentration row."""

    asset: str
    weight: float
    cumulative_weight: float


class RiskResponse(ApiModel):
    """Risk analysis response for the web frontend."""

    data_mode: DataMode
    used_demo_data: bool
    data_source: DataSourceResponse
    drawdown: list[TimeSeriesPoint]
    max_drawdown_period: DrawdownPeriodResponse
    top_drawdown_periods: list[DrawdownPeriodResponse]
    worst_months: list[PeriodReturnResponse]
    worst_years: list[PeriodReturnResponse]
    rolling_volatility: list[TimeSeriesPoint]
    rolling_correlation: list[TimeSeriesPoint] | None = None
    stress_tests: list[StressTestResponse]
    exposure_by_asset_class: list[ExposureResponse]
    exposure_by_region: list[ExposureResponse]
    exposure_by_style: list[ExposureResponse]
    concentration: list[ConcentrationResponse]
