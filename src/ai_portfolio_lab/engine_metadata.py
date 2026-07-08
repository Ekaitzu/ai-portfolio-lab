"""Central application and financial-engine metadata."""

from dataclasses import dataclass
from typing import Literal

APPLICATION_VERSION = "1.8.0"
FINANCIAL_ENGINE_VERSION = "1.1.0"
FORMULA_SPEC_VERSION = "1.1"
PRICE_POLICY_VERSION = "1.0"
CURRENCY_POLICY_VERSION = "1.0"
INFLATION_POLICY_VERSION = "1.0"

PriceField = Literal["Adj Close", "Close"]
AdjustmentBasis = Literal[
    "provider_adjusted_close",
    "provider_adjusted_ohlc",
    "raw_market_close",
    "raw_fx_close",
    "exact_nav",
]
SeriesKind = Literal[
    "provider_adjusted_market_price",
    "raw_market_price",
    "fx_rate",
    "nav",
]


@dataclass(frozen=True)
class PricePolicy:
    """Numerical meaning of the provider price series used for analytics."""

    version: str
    price_field: PriceField
    adjustment_basis: AdjustmentBasis
    distributions_adjusted: bool
    splits_adjusted: bool
    series_kind: SeriesKind
    description: str


YFINANCE_ADJUSTED_CLOSE_POLICY = PricePolicy(
    version=PRICE_POLICY_VERSION,
    price_field="Adj Close",
    adjustment_basis="provider_adjusted_close",
    distributions_adjusted=True,
    splits_adjusted=True,
    series_kind="provider_adjusted_market_price",
    description=(
        "Provider-adjusted historical market-price series from yfinance with "
        "auto_adjust=False and explicit Adj Close extraction."
    ),
)

YFINANCE_FX_CLOSE_POLICY = PricePolicy(
    version=PRICE_POLICY_VERSION,
    price_field="Close",
    adjustment_basis="raw_fx_close",
    distributions_adjusted=False,
    splits_adjusted=False,
    series_kind="fx_rate",
    description=(
        "Raw end-of-day FX close series from yfinance used only for currency "
        "conversion. This is a deliberate FX-rate policy, not an adjusted-price "
        "fallback."
    ),
)


def financial_engine_metadata() -> dict[str, str]:
    """Return stable metadata exposed by API responses and docs."""
    return {
        "application_version": APPLICATION_VERSION,
        "financial_engine_version": FINANCIAL_ENGINE_VERSION,
        "formula_spec_version": FORMULA_SPEC_VERSION,
        "price_policy_version": PRICE_POLICY_VERSION,
        "currency_policy_version": CURRENCY_POLICY_VERSION,
        "inflation_policy_version": INFLATION_POLICY_VERSION,
    }
