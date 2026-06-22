"""Basis-point allocation helpers for the portfolio builder."""

from __future__ import annotations

from ai_portfolio_lab.portfolio_builder.decision_table import (
    ARCHETYPES,
    CRYPTO_CAP_BPS,
    GOLD_BPS_BY_ARCHETYPE,
)
from ai_portfolio_lab.portfolio_builder.models import (
    ArchetypeId,
    CryptoPreference,
    ExposureBucket,
)

TOTAL_BPS = 10_000


def base_allocation(archetype_id: ArchetypeId) -> dict[ExposureBucket, int]:
    """Return a copy of the base archetype allocation."""
    return dict(ARCHETYPES[archetype_id].allocation_bps)


def apply_gold_allocation(
    allocation: dict[ExposureBucket, int],
    archetype_id: ArchetypeId,
) -> dict[ExposureBucket, int]:
    """Add a small optional gold diversifier by carving from core exposures."""
    gold_bps = GOLD_BPS_BY_ARCHETYPE.get(archetype_id, 0)
    if gold_bps <= 0:
        return allocation
    adjusted = dict(allocation)
    adjusted["gold"] = gold_bps
    _carve_from_core(adjusted, gold_bps)
    validate_allocation_total(adjusted)
    return adjusted


def apply_crypto_allocation(
    allocation: dict[ExposureBucket, int],
    archetype_id: ArchetypeId,
    preference: CryptoPreference,
    *,
    crypto_forced_to_zero: bool,
) -> dict[ExposureBucket, int]:
    """Add optional crypto allocation by carving from global equity."""
    if preference == "no_crypto" or crypto_forced_to_zero:
        return allocation
    crypto_bps = CRYPTO_CAP_BPS[archetype_id]
    if crypto_bps <= 0:
        return allocation
    adjusted = dict(allocation)
    if preference == "bitcoin_only":
        adjusted["bitcoin"] = crypto_bps
        adjusted["ethereum"] = 0
    else:
        ethereum = crypto_bps * 30 // 100
        bitcoin = crypto_bps - ethereum
        adjusted["bitcoin"] = bitcoin
        adjusted["ethereum"] = ethereum
    _carve_from_core(adjusted, crypto_bps)
    validate_allocation_total(adjusted)
    return adjusted


def validate_allocation_total(allocation: dict[ExposureBucket, int]) -> None:
    """Require exact 100% basis-point allocation."""
    total = sum(allocation.values())
    if total != TOTAL_BPS:
        raise ValueError(
            f"Allocation must total {TOTAL_BPS} basis points, got {total}."
        )
    if any(value < 0 for value in allocation.values()):
        raise ValueError("Allocation cannot contain negative weights.")


def nonzero_allocation(
    allocation: dict[ExposureBucket, int],
) -> dict[ExposureBucket, int]:
    """Return non-zero allocation buckets in deterministic order."""
    order: tuple[ExposureBucket, ...] = (
        "global_equity",
        "global_bonds",
        "short_defensive_bonds",
        "gold",
        "bitcoin",
        "ethereum",
    )
    return {
        bucket: allocation[bucket] for bucket in order if allocation.get(bucket, 0) > 0
    }


def _carve_from_core(allocation: dict[ExposureBucket, int], amount_bps: int) -> None:
    remaining = amount_bps
    for bucket in ("global_equity", "global_bonds"):
        available = allocation[bucket]
        carve = min(available, remaining)
        allocation[bucket] = available - carve
        remaining -= carve
        if remaining == 0:
            break
    if remaining != 0:
        raise ValueError("Core allocation is too small for the requested carve-out.")
