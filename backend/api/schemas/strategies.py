"""Strategy comparison API schemas."""

from pydantic import Field, field_validator

from ai_portfolio_lab.backtesting import RebalanceFrequency
from ai_portfolio_lab.strategies import StrategyType
from backend.api.schemas.backtest import (
    BacktestRequest,
    MetricsResponse,
    TimeSeriesPoint,
    TransactionPoint,
)
from backend.api.schemas.common import ApiModel, DataMode, DataSourceResponse


class StrategyParametersRequest(ApiModel):
    """Request parameters for one educational strategy."""

    strategy_type: StrategyType
    rebalance_frequency: RebalanceFrequency = "monthly"
    lookback_periods: int = Field(default=252, gt=0)
    top_n: int = Field(default=1, gt=0)
    trend_window: int = Field(default=200, gt=1)
    volatility_window: int = Field(default=63, gt=1)
    target_volatility: float = Field(default=0.10, gt=0)
    cash_like_asset: str | None = None
    defensive_instrument_id: str | None = None

    @field_validator("cash_like_asset")
    @classmethod
    def normalize_cash_like_asset(cls, value: str | None) -> str | None:
        """Trim optional cash-like asset."""
        if value is None:
            return None
        normalized = value.strip()
        return normalized or None

    @field_validator("defensive_instrument_id")
    @classmethod
    def normalize_defensive_instrument_id(cls, value: str | None) -> str | None:
        """Trim optional defensive instrument ID."""
        if value is None:
            return None
        normalized = value.strip()
        return normalized or None


class StrategyComparisonRequest(BacktestRequest):
    """Request body for comparing educational strategies."""

    strategies: list[StrategyParametersRequest] = Field(min_length=1)


class StrategyComparisonRow(ApiModel):
    """One row from the strategy comparison table."""

    strategy: str
    final_value: float
    total_return: float
    cagr: float
    annualized_volatility: float
    max_drawdown: float
    sharpe_ratio: float
    sortino_ratio: float
    calmar_ratio: float
    transaction_costs: float


class StrategyRunResponse(ApiModel):
    """Serialized strategy run."""

    strategy_type: StrategyType
    name: str
    portfolio_values: list[TimeSeriesPoint]
    drawdown: list[TimeSeriesPoint]
    metrics: MetricsResponse
    transactions: list[TransactionPoint]


class StrategyComparisonResponse(ApiModel):
    """Strategy comparison response for the web frontend."""

    data_mode: DataMode
    used_demo_data: bool
    data_source: DataSourceResponse
    comparison: list[StrategyComparisonRow]
    runs: list[StrategyRunResponse]
