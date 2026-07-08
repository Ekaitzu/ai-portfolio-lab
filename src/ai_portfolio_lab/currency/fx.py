"""Deterministic FX conversion and no-lookahead alignment."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
import pandas as pd

from ai_portfolio_lab.currency.policy import (
    CURRENCY_POLICY_VERSION,
    SUPPORTED_REPORTING_CURRENCIES,
    CurrencyCode,
    QuoteConvention,
)

MAX_FX_STALENESS_CALENDAR_DAYS = 4
FxUse = Literal["identity", "direct", "inverse"]


class CurrencyConversionError(ValueError):
    """Base error for currency conversion policy failures."""


class UnsupportedCurrencyConversionError(CurrencyConversionError):
    """Raised when no verified direct or inverse FX path exists."""


class FxCoverageError(CurrencyConversionError):
    """Raised when FX observations cannot support requested valuation dates."""


@dataclass(frozen=True)
class FxPairDefinition:
    """Verified provider FX pair and quote convention."""

    provider: str
    provider_symbol: str
    numerator_currency: CurrencyCode
    denominator_currency: CurrencyCode
    quote_convention: QuoteConvention
    currency_policy_version: str = CURRENCY_POLICY_VERSION


@dataclass(frozen=True)
class FxConversionPlan:
    """How to convert one source currency into one reporting currency."""

    source_currency: CurrencyCode
    reporting_currency: CurrencyCode
    use: FxUse
    pair: FxPairDefinition | None
    inversion_applied: bool

    @property
    def provider_symbol(self) -> str | None:
        """Return the provider symbol if this plan requires an FX pair."""
        return None if self.pair is None else self.pair.provider_symbol


@dataclass(frozen=True)
class FxAlignment:
    """Aligned conversion rates and diagnostics for valuation dates."""

    conversion_rates: pd.Series
    fx_observation_dates: pd.Series
    staleness_calendar_days: pd.Series
    max_staleness_calendar_days: int
    effective_start_date: str
    effective_end_date: str


FX_PAIRS: tuple[FxPairDefinition, ...] = (
    FxPairDefinition(
        provider="yfinance",
        provider_symbol="EURUSD=X",
        numerator_currency="EUR",
        denominator_currency="USD",
        quote_convention="USD_PER_EUR",
    ),
    FxPairDefinition(
        provider="yfinance",
        provider_symbol="EURGBP=X",
        numerator_currency="EUR",
        denominator_currency="GBP",
        quote_convention="GBP_PER_EUR",
    ),
    FxPairDefinition(
        provider="yfinance",
        provider_symbol="GBPUSD=X",
        numerator_currency="GBP",
        denominator_currency="USD",
        quote_convention="USD_PER_GBP",
    ),
)


def resolve_fx_conversion(
    source_currency: str,
    reporting_currency: str,
) -> FxConversionPlan:
    """Resolve identity, direct, or inverse conversion using verified mappings."""
    source = _as_supported_currency(source_currency)
    reporting = _as_supported_currency(reporting_currency)
    if source == reporting:
        return FxConversionPlan(
            source_currency=source,
            reporting_currency=reporting,
            use="identity",
            pair=None,
            inversion_applied=False,
        )

    for pair in FX_PAIRS:
        if pair.numerator_currency == source and pair.denominator_currency == reporting:
            return FxConversionPlan(
                source_currency=source,
                reporting_currency=reporting,
                use="direct",
                pair=pair,
                inversion_applied=False,
            )
        if pair.numerator_currency == reporting and pair.denominator_currency == source:
            return FxConversionPlan(
                source_currency=source,
                reporting_currency=reporting,
                use="inverse",
                pair=pair,
                inversion_applied=True,
            )

    raise UnsupportedCurrencyConversionError(
        f"No verified FX conversion from {source} to {reporting}."
    )


def conversion_rate_series(
    provider_rates: pd.Series,
    plan: FxConversionPlan,
) -> pd.Series:
    """Convert provider rates into reporting currency per source currency."""
    if plan.use == "identity":
        rates = provider_rates.astype(float).copy()
        rates.loc[:] = 1.0
        return rates.rename(f"{plan.source_currency}_{plan.reporting_currency}")

    validated = _validate_fx_rates(provider_rates)
    if plan.use == "direct":
        return validated.rename(f"{plan.source_currency}_{plan.reporting_currency}")
    return (1.0 / validated).rename(f"{plan.source_currency}_{plan.reporting_currency}")


def align_fx_rates(
    provider_rates: pd.Series,
    valuation_dates: pd.DatetimeIndex,
    plan: FxConversionPlan,
    *,
    max_staleness_days: int = MAX_FX_STALENESS_CALENDAR_DAYS,
) -> FxAlignment:
    """Align FX to valuation dates using latest same-day or earlier observation."""
    if valuation_dates.empty:
        raise FxCoverageError("FX alignment requires at least one valuation date.")

    dates = pd.DatetimeIndex(valuation_dates).sort_values()
    dates.name = "date"

    if plan.use == "identity":
        rates = pd.Series(1.0, index=dates, name="identity_fx_rate")
        identity_observation_dates = pd.Series(
            dates,
            index=dates,
            name="fx_observation_date",
        )
        identity_staleness = pd.Series(0, index=dates, name="staleness_calendar_days")
        return FxAlignment(
            conversion_rates=rates,
            fx_observation_dates=identity_observation_dates,
            staleness_calendar_days=identity_staleness,
            max_staleness_calendar_days=0,
            effective_start_date=f"{dates[0]:%Y-%m-%d}",
            effective_end_date=f"{dates[-1]:%Y-%m-%d}",
        )

    conversion_rates = conversion_rate_series(provider_rates, plan)
    conversion_rates = conversion_rates.sort_index()
    conversion_rates.index = pd.DatetimeIndex(conversion_rates.index).tz_localize(None)
    conversion_rates.index.name = "date"

    observed_index = pd.DatetimeIndex(conversion_rates.dropna().index).sort_values()
    if observed_index.empty:
        raise FxCoverageError("FX provider data contains no usable observations.")

    aligned_values: list[float] = []
    observation_dates: list[pd.Timestamp] = []
    staleness_values: list[int] = []
    for valuation_date in dates:
        position = observed_index.searchsorted(
            pd.Timestamp(valuation_date),
            side="right",
        )
        if position == 0:
            raise FxCoverageError(
                "FX coverage cannot be established before the first observation."
            )
        fx_date = pd.Timestamp(observed_index[int(position) - 1])
        stale_days = (pd.Timestamp(valuation_date).date() - fx_date.date()).days
        if stale_days < 0:
            raise FxCoverageError("FX alignment attempted to use a future observation.")
        if stale_days > max_staleness_days:
            raise FxCoverageError(
                "FX coverage is insufficient because the latest prior observation "
                f"is {stale_days} calendar days old."
            )
        aligned_values.append(float(conversion_rates.loc[fx_date]))
        observation_dates.append(fx_date)
        staleness_values.append(stale_days)

    aligned = pd.Series(aligned_values, index=dates, name=conversion_rates.name)
    obs = pd.Series(observation_dates, index=dates, name="fx_observation_date")
    stale = pd.Series(staleness_values, index=dates, name="staleness_calendar_days")
    return FxAlignment(
        conversion_rates=aligned,
        fx_observation_dates=obs,
        staleness_calendar_days=stale,
        max_staleness_calendar_days=int(stale.max()),
        effective_start_date=f"{dates[0]:%Y-%m-%d}",
        effective_end_date=f"{dates[-1]:%Y-%m-%d}",
    )


def _validate_fx_rates(rates: pd.Series) -> pd.Series:
    clean = rates.astype(float).dropna()
    if clean.empty:
        raise FxCoverageError("FX provider data contains no usable rates.")
    values = clean.to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise FxCoverageError("FX rates must be finite.")
    if (values <= 0.0).any():
        raise FxCoverageError("FX rates must be positive before conversion.")
    return clean


def _as_supported_currency(value: str) -> CurrencyCode:
    normalized = value.strip().upper()
    if normalized not in SUPPORTED_REPORTING_CURRENCIES:
        raise UnsupportedCurrencyConversionError(
            f"Unsupported reporting or source currency: {value}."
        )
    return normalized
