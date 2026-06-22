"""Portfolio-builder API schemas."""

from typing import Literal

from backend.api.schemas.common import ApiModel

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


class PortfolioBuilderRequest(ApiModel):
    """Request body for the educational builder."""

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


class DimensionAssessmentResponse(ApiModel):
    """Public dimension assessment."""

    name: str
    level: str
    description: str
    rule_ids: list[str]


class RuleReasonResponse(ApiModel):
    """Public named rule explanation."""

    rule_id: str
    title: str
    explanation: str


class ConstraintResponse(ApiModel):
    """Public blocker or cap trigger."""

    rule_id: str
    title: str
    explanation: str
    max_equity_bps: int | None = None
    min_defensive_bps: int | None = None
    crypto_allowed: bool = True


class AllocationRangeResponse(ApiModel):
    """Allowed range for an exposure bucket."""

    bucket: str
    minimum_bps: int
    maximum_bps: int


class AllocationEntryResponse(ApiModel):
    """Selected allocation for one exposure bucket."""

    bucket: str
    weight_bps: int


class InstrumentCandidateResponse(ApiModel):
    """Instrument selected or shown as an alternative."""

    instrument_id: str
    exposure_bucket: str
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


class PortfolioBuilderResponse(ApiModel):
    """Complete educational builder response."""

    normalized_answers: PortfolioBuilderRequest
    dimension_assessments: list[DimensionAssessmentResponse]
    triggered_blockers: list[ConstraintResponse]
    triggered_caps: list[ConstraintResponse]
    warnings: list[RuleReasonResponse]
    profile_label: str
    archetype_id: str | None
    allocation_ranges: list[AllocationRangeResponse]
    selected_allocation_bps: list[AllocationEntryResponse] | None
    proposed_instruments: list[InstrumentCandidateResponse]
    alternative_instruments: list[InstrumentCandidateResponse]
    reasons: list[RuleReasonResponse]
    can_apply: bool
    builder_version: str
    rule_set_version: str
    catalog_version: str
    catalog_verified_at: str
