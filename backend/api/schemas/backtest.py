"""Backtest API schemas."""

from datetime import date
from typing import Self

from pydantic import Field, field_validator, model_validator

from ai_portfolio_lab.backtesting import RebalanceFrequency
from ai_portfolio_lab.domain import DEFAULT_ASSET_CATALOG
from backend.api.schemas.common import ApiModel, DataMode, DataSourceResponse


class BacktestRequest(ApiModel):
    """Request body for a historical simulation."""

    symbols: list[str] = Field(min_length=1)
    start_date: date
    end_date: date
    weights: dict[str, float] = Field(min_length=1)
    initial_capital: float = Field(gt=0)
    monthly_contribution: float = Field(default=0.0, ge=0)
    monthly_withdrawal: float = Field(default=0.0, ge=0)
    rebalance_frequency: RebalanceFrequency = "none"
    transaction_cost_rate: float = Field(default=0.0, ge=0)
    benchmark_symbol: str | None = None
    data_mode: DataMode = "demo"

    @field_validator("symbols")
    @classmethod
    def normalize_symbols(cls, symbols: list[str]) -> list[str]:
        """Trim symbols and require uniqueness."""
        normalized = [symbol.strip() for symbol in symbols if symbol.strip()]
        if not normalized:
            raise ValueError("At least one symbol is required.")
        if len(set(normalized)) != len(normalized):
            raise ValueError("Symbols must be unique.")
        return normalized

    @field_validator("weights")
    @classmethod
    def validate_weights(cls, weights: dict[str, float]) -> dict[str, float]:
        """Normalize and validate decimal weights."""
        normalized = {
            symbol.strip(): float(weight) for symbol, weight in weights.items()
        }
        if not normalized:
            raise ValueError("At least one weight is required.")
        if any(not symbol for symbol in normalized):
            raise ValueError("Weight symbols cannot be blank.")
        if any(weight < 0 for weight in normalized.values()):
            raise ValueError("Weights must be non-negative.")
        total = sum(normalized.values())
        if abs(total - 1.0) > 1e-6:
            raise ValueError("Weights must sum to 1.0.")
        return normalized

    @field_validator("benchmark_symbol")
    @classmethod
    def normalize_benchmark(cls, benchmark_symbol: str | None) -> str | None:
        """Trim optional benchmark symbol."""
        if benchmark_symbol is None:
            return None
        normalized = benchmark_symbol.strip()
        return normalized or None

    @model_validator(mode="after")
    def validate_cross_fields(self) -> Self:
        """Validate relationships between fields."""
        if self.start_date >= self.end_date:
            raise ValueError("start_date must be before end_date.")
        if set(self.weights) != set(self.symbols):
            raise ValueError(
                "Weights must be provided for exactly the selected symbols."
            )
        if (
            self.benchmark_symbol is not None
            and self.benchmark_symbol not in DEFAULT_ASSET_CATALOG
        ):
            raise ValueError("benchmark_symbol must be one of the supported assets.")
        return self


class TimeSeriesPoint(ApiModel):
    """A date/value point serialized from a pandas Series."""

    date: str
    value: float


class WeightPoint(ApiModel):
    """A date/weight point serialized from a pandas DataFrame row."""

    date: str
    weights: dict[str, float]


class AnnualReturnPoint(ApiModel):
    """Annual return point."""

    year: int
    value: float


class TransactionPoint(ApiModel):
    """Transaction log row."""

    date: str
    asset: str
    trade_value: float
    shares_delta: float
    price: float
    cost: float
    reason: str


class MetricsResponse(ApiModel):
    """Portfolio metrics response."""

    cagr: float
    annualized_volatility: float
    max_drawdown: float
    sharpe_ratio: float
    sortino_ratio: float
    calmar_ratio: float


class BacktestResponse(ApiModel):
    """Backtest response serialized for the web frontend."""

    data_mode: DataMode
    used_demo_data: bool
    data_source: DataSourceResponse
    portfolio_values: list[TimeSeriesPoint]
    returns: list[TimeSeriesPoint]
    weights: list[WeightPoint]
    transactions: list[TransactionPoint]
    metrics: MetricsResponse
    annual_returns: list[AnnualReturnPoint]
    benchmark_values: list[TimeSeriesPoint] | None = None
