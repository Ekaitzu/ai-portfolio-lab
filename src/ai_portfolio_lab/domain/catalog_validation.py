"""Offline validation helpers for the instrument catalog."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass

from ai_portfolio_lab.domain.catalog import (
    EXPOSURE_BY_ID,
    EXPOSURES,
    HISTORICAL_SERIES,
    INSTRUMENT_BY_ID,
    INSTRUMENTS,
    LISTINGS,
    SERIES_BY_INSTRUMENT_ID,
)

_ISIN_PATTERN = re.compile(r"^[A-Z]{2}[A-Z0-9]{9}\d$")


@dataclass(frozen=True)
class CatalogValidationResult:
    """Offline catalog validation result."""

    errors: tuple[str, ...]
    warnings: tuple[str, ...]

    @property
    def ok(self) -> bool:
        """Return whether validation completed without errors."""
        return not self.errors


def validate_isin(isin: str) -> bool:
    """Validate an ISIN using format and check-digit rules."""
    normalized = isin.strip().upper()
    if not _ISIN_PATTERN.fullmatch(normalized):
        return False
    expanded = "".join(_expand_isin_character(character) for character in normalized)
    total = 0
    should_double = False
    for character in reversed(expanded):
        digit = int(character)
        if should_double:
            digit *= 2
        total += digit // 10 + digit % 10
        should_double = not should_double
    return total % 10 == 0


def validate_catalog() -> CatalogValidationResult:
    """Run deterministic offline validation over catalog relationships."""
    errors: list[str] = []
    warnings: list[str] = []

    _extend_duplicate_errors(
        errors,
        "exposure id",
        (exposure.id for exposure in EXPOSURES),
    )
    _extend_duplicate_errors(
        errors,
        "instrument id",
        (instrument.id for instrument in INSTRUMENTS),
    )
    _extend_duplicate_errors(
        errors,
        "listing id",
        (listing.id for listing in LISTINGS),
    )
    _extend_duplicate_errors(
        errors,
        "series id",
        (series.id for series in HISTORICAL_SERIES),
    )

    isins = [instrument.isin for instrument in INSTRUMENTS if instrument.isin]
    _extend_duplicate_errors(errors, "ISIN", isins)
    for isin in isins:
        if not validate_isin(isin):
            errors.append(f"Invalid ISIN checksum or format: {isin}")

    for instrument in INSTRUMENTS:
        if instrument.exposure_id not in EXPOSURE_BY_ID:
            errors.append(f"{instrument.id} references missing exposure")
        if instrument.verification_status == "verified":
            if instrument.official_product_url is None:
                errors.append(f"{instrument.id} is missing official product URL")
            if instrument.metadata_verified_at is None:
                errors.append(f"{instrument.id} is missing metadata verification date")

    preferred_counts = Counter(
        listing.instrument_id
        for listing in LISTINGS
        if listing.is_preferred_data_listing
    )
    for listing in LISTINGS:
        if listing.instrument_id not in INSTRUMENT_BY_ID:
            errors.append(f"{listing.id} references missing instrument")
        if (
            listing.verification_status == "verified"
            and listing.listing_verified_at is None
        ):
            errors.append(f"{listing.id} is missing listing verification date")
    for instrument in INSTRUMENTS:
        count = preferred_counts.get(instrument.id, 0)
        if instrument.available_for_portfolio and count != 1:
            errors.append(
                f"{instrument.id} must have exactly one preferred simulation listing"
            )
        if not instrument.available_for_portfolio and count > 1:
            errors.append(f"{instrument.id} has multiple preferred listings")

    for series in HISTORICAL_SERIES:
        series_instrument = INSTRUMENT_BY_ID.get(series.instrument_id)
        if series_instrument is None:
            errors.append(f"{series.id} references missing instrument")
            continue
        if series.available_for_simulation:
            if series.series_type != "exact_market_price":
                errors.append(
                    f"{series.id} simulation series must be exact market price"
                )
            if not series.exact_instrument_history:
                errors.append(f"{series.id} simulation series must be exact history")
            if not series.provider_symbol:
                errors.append(
                    f"{series.id} simulation series is missing provider symbol"
                )
            if not series_instrument.available_for_portfolio:
                errors.append(f"{series.id} simulates a non-portfolio instrument")
        elif series.series_type in {"index_proxy", "reference_only"}:
            if series.series_type == "index_proxy" and not series.proxy_explanation:
                errors.append(f"{series.id} proxy series is missing explanation")
        if series.verification_status == "verified" and series.verified_at is None:
            errors.append(f"{series.id} is missing provider-series verification date")

    for instrument in INSTRUMENTS:
        if instrument.id not in SERIES_BY_INSTRUMENT_ID:
            errors.append(f"{instrument.id} is missing a historical-series record")
        if (
            instrument.available_for_portfolio
            and not SERIES_BY_INSTRUMENT_ID[instrument.id].available_for_simulation
        ):
            errors.append(
                f"{instrument.id} is portfolio-enabled without simulation series"
            )
        if not instrument.available_for_portfolio:
            warnings.append(f"{instrument.id} is browsable only")

    return CatalogValidationResult(errors=tuple(errors), warnings=tuple(warnings))


def _expand_isin_character(character: str) -> str:
    if character.isdigit():
        return character
    return str(ord(character) - ord("A") + 10)


def _extend_duplicate_errors(
    errors: list[str],
    label: str,
    values: Iterable[object],
) -> None:
    counts = Counter(str(value) for value in values)
    for value, count in counts.items():
        if count > 1:
            errors.append(f"Duplicate {label}: {value}")
