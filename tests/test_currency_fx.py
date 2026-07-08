"""Currency conversion policy tests."""

import pandas as pd
import pytest

from ai_portfolio_lab.currency import (
    MAX_FX_STALENESS_CALENDAR_DAYS,
    FxCoverageError,
    UnsupportedCurrencyConversionError,
    align_fx_rates,
    conversion_rate_series,
    resolve_fx_conversion,
)


def test_direct_and_inverse_fx_mapping_are_explicit() -> None:
    direct = resolve_fx_conversion("EUR", "USD")
    inverse = resolve_fx_conversion("USD", "EUR")

    assert direct.provider_symbol == "EURUSD=X"
    assert direct.use == "direct"
    assert direct.inversion_applied is False
    assert inverse.provider_symbol == "EURUSD=X"
    assert inverse.use == "inverse"
    assert inverse.inversion_applied is True


def test_unsupported_currency_conversion_raises() -> None:
    with pytest.raises(UnsupportedCurrencyConversionError):
        resolve_fx_conversion("CHF", "EUR")


def test_inverse_conversion_rejects_non_positive_rates_before_inversion() -> None:
    plan = resolve_fx_conversion("USD", "EUR")
    rates = pd.Series(
        [1.1, 0.0],
        index=pd.to_datetime(["2024-01-02", "2024-01-03"]),
    )

    with pytest.raises(FxCoverageError):
        conversion_rate_series(rates, plan)


def test_friday_fx_supports_weekend_crypto_without_lookahead() -> None:
    plan = resolve_fx_conversion("USD", "EUR")
    rates = pd.Series(
        [0.92],
        index=pd.to_datetime(["2024-01-05"]),
        name="EURUSD=X",
    )
    valuation_dates = pd.DatetimeIndex(pd.to_datetime(["2024-01-06", "2024-01-07"]))

    aligned = align_fx_rates(rates, valuation_dates, plan)

    assert aligned.fx_observation_dates.dt.strftime("%Y-%m-%d").tolist() == [
        "2024-01-05",
        "2024-01-05",
    ]
    assert aligned.staleness_calendar_days.tolist() == [1, 2]
    assert aligned.max_staleness_calendar_days == 2


def test_alignment_never_uses_future_monday_fx_for_sunday() -> None:
    plan = resolve_fx_conversion("USD", "EUR")
    rates = pd.Series(
        [0.91],
        index=pd.to_datetime(["2024-01-08"]),
        name="EURUSD=X",
    )

    with pytest.raises(FxCoverageError):
        align_fx_rates(rates, pd.DatetimeIndex(["2024-01-07"]), plan)


def test_stale_fx_beyond_policy_is_rejected() -> None:
    plan = resolve_fx_conversion("USD", "EUR")
    rates = pd.Series(
        [0.91],
        index=pd.to_datetime(["2024-01-01"]),
        name="EURUSD=X",
    )

    with pytest.raises(FxCoverageError):
        align_fx_rates(rates, pd.DatetimeIndex(["2024-01-06"]), plan)

    assert MAX_FX_STALENESS_CALENDAR_DAYS == 4
