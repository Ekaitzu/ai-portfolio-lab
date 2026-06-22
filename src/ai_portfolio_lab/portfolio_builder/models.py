"""Typed domain models for the educational portfolio builder."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

BUILDER_VERSION = "1.6.0"
RULE_SET_VERSION = "1.0"
CATALOG_VERSION = "2026-06-21"

DimensionLevel = Literal["very_low", "low", "moderate", "high", "very_high"]
Goal = Literal[
    "long_term_wealth",
    "retirement",
    "home_purchase",
    "capital_preservation",
    "future_income",
    "learning",
]
TimeHorizon = Literal["under_2", "2_to_5", "5_to_10", "10_to_20", "over_20"]
LiquidityTiming = Literal["under_2", "2_to_5", "over_5", "unlikely"]
EmergencyReserve = Literal["none", "partial", "adequate", "strong"]
IncomeStability = Literal[
    "uncertain",
    "moderately_stable",
    "stable",
    "highly_stable_with_buffer",
]
KnownExpense = Literal["required_soon", "possible", "not_expected"]
LossCapacity = Literal[
    "major_harm",
    "difficult_manageable",
    "uncomfortable",
    "manageable",
]
LossReaction = Literal[
    "sell_most",
    "reduce_risk",
    "wait",
    "continue_contributions",
    "consider_adding",
]
Experience = Literal[
    "none",
    "basic_index_funds",
    "diversified_portfolios",
    "bonds_factors_strategies",
    "advanced",
]
ContributionPattern = Literal["one_time", "monthly", "irregular", "combination"]
ProductPreference = Literal[
    "index_mutual_funds_only",
    "ucits_etfs_only",
    "either",
    "no_preference",
]
CryptoPreference = Literal["no_crypto", "bitcoin_only", "bitcoin_and_ethereum"]
ArchetypeId = Literal[
    "capital_preservation",
    "cautious",
    "balanced",
    "growth",
    "high_growth",
]
ExposureBucket = Literal[
    "global_equity",
    "global_bonds",
    "short_defensive_bonds",
    "gold",
    "bitcoin",
    "ethereum",
]


@dataclass(frozen=True)
class ProfileQuestionnaire:
    """Normalized questionnaire answers."""

    goal: Goal
    time_horizon: TimeHorizon
    liquidity_timing: LiquidityTiming
    emergency_reserve: EmergencyReserve
    income_stability: IncomeStability
    known_expense: KnownExpense
    loss_capacity: LossCapacity
    loss_reaction: LossReaction
    experience: Experience
    contribution_pattern: ContributionPattern
    product_preference: ProductPreference
    broad_diversified_only: bool
    exclude_thematic_sector: bool
    crypto_preference: CryptoPreference


@dataclass(frozen=True)
class DimensionAssessment:
    """One profile dimension and the named rules behind it."""

    name: str
    level: DimensionLevel
    description: str
    rule_ids: tuple[str, ...]


@dataclass(frozen=True)
class RuleReason:
    """A named deterministic rule explanation."""

    rule_id: str
    title: str
    explanation: str


@dataclass(frozen=True)
class ConstraintTrigger:
    """A triggered blocker or cap."""

    rule_id: str
    title: str
    explanation: str
    max_equity_bps: int | None = None
    min_defensive_bps: int | None = None
    crypto_allowed: bool = True


@dataclass(frozen=True)
class AllocationRange:
    """Allowed archetype range for one exposure bucket."""

    bucket: ExposureBucket
    minimum_bps: int
    maximum_bps: int


@dataclass(frozen=True)
class AllocationEntry:
    """Selected allocation for one exposure bucket."""

    bucket: ExposureBucket
    weight_bps: int


@dataclass(frozen=True)
class InstrumentCandidate:
    """Instrument selected or shown as an alternative for an exposure bucket."""

    instrument_id: str
    exposure_bucket: ExposureBucket
    exposure_id: str
    legal_name: str
    short_name: str
    isin: str | None
    vehicle_type: str
    ongoing_cost_percent: float | None
    available_for_simulation: bool
    exact_history: bool
    preference_match: bool
    reason: str


@dataclass(frozen=True)
class PortfolioBuilderResult:
    """Complete educational builder result."""

    normalized_answers: ProfileQuestionnaire
    dimension_assessments: tuple[DimensionAssessment, ...]
    triggered_blockers: tuple[ConstraintTrigger, ...]
    triggered_caps: tuple[ConstraintTrigger, ...]
    warnings: tuple[RuleReason, ...]
    profile_label: str
    archetype_id: ArchetypeId | None
    allocation_ranges: tuple[AllocationRange, ...]
    selected_allocation: tuple[AllocationEntry, ...] | None
    proposed_instruments: tuple[InstrumentCandidate, ...]
    alternative_instruments: tuple[InstrumentCandidate, ...]
    reasons: tuple[RuleReason, ...]
    can_apply: bool
    builder_version: str = BUILDER_VERSION
    rule_set_version: str = RULE_SET_VERSION
    catalog_version: str = CATALOG_VERSION
    catalog_verified_at: str = CATALOG_VERSION
