from collections import Counter

from ai_portfolio_lab.domain import (
    EXPOSURE_BY_ID,
    HISTORICAL_SERIES,
    INSTRUMENTS,
    LISTINGS,
    SERIES_BY_INSTRUMENT_ID,
)
from ai_portfolio_lab.domain.catalog_validation import validate_catalog, validate_isin


def test_catalog_has_at_least_30_verified_real_instruments() -> None:
    real_instruments = [
        instrument
        for instrument in INSTRUMENTS
        if instrument.vehicle_type != "legacy_proxy"
    ]

    assert len(real_instruments) >= 30
    assert all(
        instrument.verification_status == "verified" for instrument in real_instruments
    )


def test_catalog_counts_by_vehicle_type() -> None:
    counts = Counter(instrument.vehicle_type for instrument in INSTRUMENTS)

    assert counts["ucits_etf"] >= 15
    assert counts["index_mutual_fund"] >= 8
    assert counts["etc"] >= 2
    assert counts["cryptoasset"] == 2
    assert counts["legacy_proxy"] == 5


def test_catalog_validation_passes_offline() -> None:
    result = validate_catalog()

    assert result.errors == ()


def test_non_null_isins_are_unique_and_have_valid_checksum() -> None:
    isins = [instrument.isin for instrument in INSTRUMENTS if instrument.isin]

    assert len(isins) == len(set(isins))
    assert all(validate_isin(isin) for isin in isins)


def test_references_are_valid_across_catalog_layers() -> None:
    instrument_ids = {instrument.id for instrument in INSTRUMENTS}

    assert all(instrument.exposure_id in EXPOSURE_BY_ID for instrument in INSTRUMENTS)
    assert all(listing.instrument_id in instrument_ids for listing in LISTINGS)
    assert all(series.instrument_id in instrument_ids for series in HISTORICAL_SERIES)
    assert instrument_ids == set(SERIES_BY_INSTRUMENT_ID)


def test_simulation_enabled_instruments_require_exact_usable_series() -> None:
    for instrument in INSTRUMENTS:
        series = SERIES_BY_INSTRUMENT_ID[instrument.id]
        if instrument.available_for_portfolio:
            assert series.available_for_simulation is True
            assert series.series_type == "exact_market_price"
            assert series.exact_instrument_history is True
            assert series.provider_symbol is not None
        else:
            assert series.available_for_simulation is False


def test_metadata_verification_and_provider_series_verification_are_distinct() -> None:
    for instrument in INSTRUMENTS:
        series = SERIES_BY_INSTRUMENT_ID[instrument.id]
        assert instrument.metadata_verified_at is not None
        if series.available_for_simulation:
            assert series.verified_at is not None
            assert series.verification_method is not None


def test_core_instruments_span_multiple_exposures_and_crypto_is_separate() -> None:
    core_exposures = {
        instrument.exposure_id
        for instrument in INSTRUMENTS
        if instrument.is_core_instrument
    }
    crypto = [
        instrument
        for instrument in INSTRUMENTS
        if instrument.vehicle_type == "cryptoasset"
    ]

    assert len(core_exposures) >= 5
    assert {item.id for item in crypto} == {"crypto.bitcoin", "crypto.ethereum"}
    assert all(
        EXPOSURE_BY_ID[item.exposure_id].asset_class == "cryptoasset" for item in crypto
    )


def test_catalog_copy_does_not_claim_broker_availability() -> None:
    prohibited = (
        "available at your broker",
        "commission-free",
        "tax-efficient",
        "available to every spanish investor",
    )
    catalog_text = "\n".join(
        [
            instrument.legal_name
            + " "
            + instrument.short_name
            + " "
            + (instrument.official_product_url or "")
            for instrument in INSTRUMENTS
        ]
    ).lower()

    assert all(phrase not in catalog_text for phrase in prohibited)
