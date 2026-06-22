"""Deterministic instrument selection for builder exposure targets."""

from __future__ import annotations

from ai_portfolio_lab.domain import (
    EXPOSURE_BY_ID,
    INSTRUMENTS,
    SERIES_BY_INSTRUMENT_ID,
    InstrumentDefinition,
    get_historical_series,
)
from ai_portfolio_lab.portfolio_builder.models import (
    ExposureBucket,
    InstrumentCandidate,
    ProductPreference,
)

BUCKET_EXPOSURE_ID: dict[ExposureBucket, str] = {
    "global_equity": "equity.global_all_country",
    "global_bonds": "bond.global_aggregate_eur_hedged",
    "short_defensive_bonds": "bond.euro_government_short",
    "gold": "real_asset.gold",
    "bitcoin": "crypto.bitcoin",
    "ethereum": "crypto.ethereum",
}

PREFERRED_INSTRUMENT_ID: dict[ExposureBucket, str] = {
    "global_equity": "etf.vanguard.ftse_all_world.acc",
    "global_bonds": "etf.ishares.global_aggregate_bond_eur_hedged.acc",
    "short_defensive_bonds": "etf.ishares.euro_govt_1_3yr.dist",
    "gold": "etc.ishares.physical_gold",
    "bitcoin": "crypto.bitcoin",
    "ethereum": "crypto.ethereum",
}

CATALOG_PRIORITY: dict[str, int] = {
    instrument_id: index
    for index, instrument_id in enumerate(PREFERRED_INSTRUMENT_ID.values())
}

DISALLOWED_DEFAULT_CLASSIFICATIONS = {
    "factor",
    "sector",
    "thematic",
    "duration_fixed_income",
    "legacy",
}


def select_instruments(
    allocation: dict[ExposureBucket, int],
    product_preference: ProductPreference,
) -> tuple[tuple[InstrumentCandidate, ...], tuple[InstrumentCandidate, ...]]:
    """Select deterministic instruments and alternatives for non-zero buckets."""
    proposed: list[InstrumentCandidate] = []
    alternatives: list[InstrumentCandidate] = []
    for bucket, weight_bps in allocation.items():
        if weight_bps <= 0:
            continue
        if product_preference == "index_mutual_funds_only":
            mutual_candidates = _candidates_for_bucket(
                bucket,
                product_preference,
                simulation_required=False,
                vehicle_type="index_mutual_fund",
            )
            alternatives.extend(mutual_candidates)
            continue
        bucket_candidates = _candidates_for_bucket(
            bucket,
            product_preference,
            simulation_required=True,
        )
        if not bucket_candidates:
            raise ValueError(f"No eligible instrument for exposure bucket {bucket}.")
        proposed.append(bucket_candidates[0])
        alternatives.extend(bucket_candidates[1:4])
    _validate_no_duplicate_exposure(proposed)
    return tuple(proposed), tuple(alternatives)


def reference_fund_candidates(
    allocation: dict[ExposureBucket, int],
) -> tuple[InstrumentCandidate, ...]:
    """Return reference-only mutual fund candidates for exposure-level output."""
    candidates: list[InstrumentCandidate] = []
    for bucket, weight_bps in allocation.items():
        if weight_bps <= 0:
            continue
        candidates.extend(
            _candidates_for_bucket(
                bucket,
                "index_mutual_funds_only",
                simulation_required=False,
                vehicle_type="index_mutual_fund",
            )
        )
    return tuple(candidates)


def candidate_from_instrument(
    instrument: InstrumentDefinition,
    bucket: ExposureBucket,
    *,
    preference_match: bool,
    reason: str,
) -> InstrumentCandidate:
    """Build a public candidate object from catalog metadata."""
    series = get_historical_series(instrument.id)
    return InstrumentCandidate(
        instrument_id=instrument.id,
        exposure_bucket=bucket,
        exposure_id=instrument.exposure_id,
        legal_name=instrument.legal_name,
        short_name=instrument.short_name,
        isin=instrument.isin,
        vehicle_type=instrument.vehicle_type,
        ongoing_cost_percent=instrument.ongoing_cost_percent,
        available_for_simulation=instrument.available_for_portfolio
        and series.available_for_simulation,
        exact_history=series.exact_instrument_history,
        preference_match=preference_match,
        reason=reason,
    )


def _candidates_for_bucket(
    bucket: ExposureBucket,
    product_preference: ProductPreference,
    *,
    simulation_required: bool,
    vehicle_type: str | None = None,
) -> list[InstrumentCandidate]:
    exposure_id = BUCKET_EXPOSURE_ID[bucket]
    instruments = [
        instrument
        for instrument in INSTRUMENTS
        if instrument.exposure_id == exposure_id
    ]
    if vehicle_type is not None:
        instruments = [
            instrument
            for instrument in instruments
            if instrument.vehicle_type == vehicle_type
        ]
    if simulation_required:
        instruments = [
            instrument
            for instrument in instruments
            if _is_simulation_eligible(instrument)
            and instrument.core_classification not in DISALLOWED_DEFAULT_CLASSIFICATIONS
        ]
    ranked = sorted(
        instruments,
        key=lambda instrument: _ranking_key(instrument, bucket, product_preference),
    )
    return [
        candidate_from_instrument(
            instrument,
            bucket,
            preference_match=_vehicle_preference_score(instrument, product_preference)
            == 0,
            reason=_candidate_reason(
                instrument,
                product_preference,
                simulation_required,
            ),
        )
        for instrument in ranked
    ]


def _ranking_key(
    instrument: InstrumentDefinition,
    bucket: ExposureBucket,
    product_preference: ProductPreference,
) -> tuple[int, int, int, int, int, int, int, str]:
    series = SERIES_BY_INSTRUMENT_ID[instrument.id]
    exact_history = 0 if series.series_type == "exact_market_price" else 1
    simulation = 0 if _is_simulation_eligible(instrument) else 1
    exposure_match = 0 if instrument.exposure_id == BUCKET_EXPOSURE_ID[bucket] else 1
    core = 0 if instrument.is_core_instrument else 1
    accumulating = 0 if instrument.income_policy == "accumulating" else 1
    priority = CATALOG_PRIORITY.get(instrument.id, 1000)
    return (
        simulation,
        exact_history,
        _vehicle_preference_score(instrument, product_preference),
        exposure_match,
        core,
        accumulating,
        priority,
        instrument.id,
    )


def _vehicle_preference_score(
    instrument: InstrumentDefinition,
    product_preference: ProductPreference,
) -> int:
    if product_preference == "ucits_etfs_only":
        return 0 if instrument.vehicle_type in {"ucits_etf", "etc"} else 10
    if product_preference == "index_mutual_funds_only":
        return 0 if instrument.vehicle_type == "index_mutual_fund" else 10
    if product_preference in {"either", "no_preference"}:
        return 0 if instrument.vehicle_type in {"ucits_etf", "etc"} else 2
    return 5


def _is_simulation_eligible(instrument: InstrumentDefinition) -> bool:
    series = SERIES_BY_INSTRUMENT_ID[instrument.id]
    return (
        instrument.available_for_portfolio
        and series.available_for_simulation
        and series.exact_instrument_history
        and series.series_type == "exact_market_price"
    )


def _candidate_reason(
    instrument: InstrumentDefinition,
    product_preference: ProductPreference,
    simulation_required: bool,
) -> str:
    exposure = EXPOSURE_BY_ID[instrument.exposure_id]
    if simulation_required:
        return f"Exact simulation-compatible instrument for {exposure.display_name}."
    if product_preference == "index_mutual_funds_only":
        return (
            "Reference catalog fund for this exposure; exact supported history is "
            "not currently available for simulation."
        )
    return f"Alternative catalog instrument for {exposure.display_name}."


def _validate_no_duplicate_exposure(candidates: list[InstrumentCandidate]) -> None:
    exposure_ids = [candidate.exposure_id for candidate in candidates]
    if len(exposure_ids) != len(set(exposure_ids)):
        raise ValueError("Builder selected duplicate exposure instruments.")
