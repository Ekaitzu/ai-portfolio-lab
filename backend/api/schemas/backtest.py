"""Backtest API schemas."""

from datetime import date
from typing import Self

from pydantic import Field, field_validator, model_validator

from ai_portfolio_lab.backtesting import RebalanceFrequency
from backend.api.schemas.common import (
    ApiModel,
    DataMode,
    DataSourceResponse,
    InflationMode,
    ReportingCurrency,
)


class BacktestRequest(ApiModel):
    """Request body for a historical simulation."""

    symbols: list[str] | None = None
    instrument_ids: list[str] | None = None
    start_date: date
    end_date: date
    weights: dict[str, float] = Field(min_length=1)
    initial_capital: float = Field(gt=0)
    monthly_contribution: float = Field(default=0.0, ge=0)
    monthly_withdrawal: float = Field(default=0.0, ge=0)
    rebalance_frequency: RebalanceFrequency = "none"
    transaction_cost_rate: float = Field(default=0.0, ge=0)
    benchmark_symbol: str | None = None
    benchmark_instrument_id: str | None = None
    data_mode: DataMode = "auto"
    reporting_currency: ReportingCurrency | None = None
    inflation_mode: InflationMode = "none"
    fixed_annual_inflation_rate: float | None = None

    @field_validator("symbols")
    @classmethod
    def normalize_symbols(cls, symbols: list[str] | None) -> list[str] | None:
        """Trim symbols and require uniqueness."""
        if symbols is None:
            return None
        normalized = [symbol.strip() for symbol in symbols if symbol.strip()]
        if len(set(normalized)) != len(normalized):
            raise ValueError("Symbols must be unique.")
        return normalized

    @field_validator("instrument_ids")
    @classmethod
    def normalize_instrument_ids(
        cls,
        instrument_ids: list[str] | None,
    ) -> list[str] | None:
        """Trim instrument IDs and require uniqueness."""
        if instrument_ids is None:
            return None
        normalized = [
            instrument_id.strip()
            for instrument_id in instrument_ids
            if instrument_id.strip()
        ]
        if len(set(normalized)) != len(normalized):
            raise ValueError("Instrument IDs must be unique.")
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

    @field_validator("benchmark_instrument_id")
    @classmethod
    def normalize_benchmark_instrument(
        cls,
        benchmark_instrument_id: str | None,
    ) -> str | None:
        """Trim optional benchmark instrument ID."""
        if benchmark_instrument_id is None:
            return None
        normalized = benchmark_instrument_id.strip()
        return normalized or None

    @model_validator(mode="after")
    def validate_cross_fields(self) -> Self:
        """Validate relationships between fields."""
        if self.start_date >= self.end_date:
            raise ValueError("start_date must be before end_date.")
        if self.inflation_mode == "none":
            if self.fixed_annual_inflation_rate is not None:
                raise ValueError(
                    "fixed_annual_inflation_rate must be omitted when inflation "
                    "mode is none."
                )
        else:
            if self.fixed_annual_inflation_rate is None:
                raise ValueError(
                    "fixed_annual_inflation_rate is required for fixed inflation."
                )
            if self.fixed_annual_inflation_rate <= -1.0:
                raise ValueError("Fixed inflation rate must be greater than -100%.")
            if self.fixed_annual_inflation_rate > 0.50:
                raise ValueError("Fixed inflation rate must be no greater than 50%.")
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


class RealReturnResponse(ApiModel):
    """Optional real purchasing-power outputs."""

    real_final_account_value: float
    nominal_final_account_value: float
    nominal_cagr: float
    real_cagr: float
    purchasing_power_reference_date: str
    fixed_annual_inflation_rate: float | None
    inflation_index: list[TimeSeriesPoint]
    nominal_performance_wealth_index: list[TimeSeriesPoint]
    real_performance_wealth_index: list[TimeSeriesPoint]
    real_account_values: list[TimeSeriesPoint]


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
    real_returns: RealReturnResponse | None = None
