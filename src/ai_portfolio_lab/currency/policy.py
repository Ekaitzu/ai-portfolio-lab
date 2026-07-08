"""Typed reporting-currency and FX-pair policy."""

from typing import Literal

from ai_portfolio_lab.engine_metadata import CURRENCY_POLICY_VERSION

CurrencyCode = Literal["EUR", "USD", "GBP"]
QuoteConvention = Literal["USD_PER_EUR", "GBP_PER_EUR", "USD_PER_GBP"]

SUPPORTED_REPORTING_CURRENCIES: tuple[CurrencyCode, ...] = ("EUR", "USD", "GBP")


FX_PAIR_DEFINITIONS = {
    "EURUSD=X": {
        "provider": "yfinance",
        "provider_symbol": "EURUSD=X",
        "numerator_currency": "EUR",
        "denominator_currency": "USD",
        "quote_convention": "USD_PER_EUR",
    },
    "EURGBP=X": {
        "provider": "yfinance",
        "provider_symbol": "EURGBP=X",
        "numerator_currency": "EUR",
        "denominator_currency": "GBP",
        "quote_convention": "GBP_PER_EUR",
    },
    "GBPUSD=X": {
        "provider": "yfinance",
        "provider_symbol": "GBPUSD=X",
        "numerator_currency": "GBP",
        "denominator_currency": "USD",
        "quote_convention": "USD_PER_GBP",
    },
}

__all__ = [
    "CURRENCY_POLICY_VERSION",
    "FX_PAIR_DEFINITIONS",
    "SUPPORTED_REPORTING_CURRENCIES",
    "CurrencyCode",
    "QuoteConvention",
]
