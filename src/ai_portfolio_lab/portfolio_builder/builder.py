"""Educational profile-based portfolio builder service."""

from __future__ import annotations

from ai_portfolio_lab.portfolio_builder.allocations import (
    apply_crypto_allocation,
    apply_gold_allocation,
    base_allocation,
    nonzero_allocation,
    validate_allocation_total,
)
from ai_portfolio_lab.portfolio_builder.decision_table import (
    ANSWER_EFFECTS,
    ARCHETYPE_BY_LEVEL,
    ARCHETYPE_ORDER,
    ARCHETYPES,
    LEVEL_BY_SCORE,
    LEVEL_ORDER,
    RULE_COPY,
    AnswerEffect,
)
from ai_portfolio_lab.portfolio_builder.instruments import (
    reference_fund_candidates,
    select_instruments,
)
from ai_portfolio_lab.portfolio_builder.models import (
    AllocationEntry,
    AllocationRange,
    ArchetypeId,
    ConstraintTrigger,
    DimensionAssessment,
    DimensionLevel,
    PortfolioBuilderResult,
    ProfileQuestionnaire,
    RuleReason,
)

BLOCKER_RULE_IDS = {
    "HORIZON_UNDER_2_BLOCKER",
    "LIQUIDITY_UNDER_2_BLOCKER",
    "KNOWN_NEAR_TERM_EXPENSE_BLOCKER",
}

RESTRICTIVE_CAP_RULE_IDS = {
    "HORIZON_2_TO_5_CAP",
    "HIGH_LIQUIDITY_CAP",
    "LOW_LOSS_CAPACITY_CAP",
    "LOW_LOSS_TOLERANCE_CAP",
    "PARTIAL_RESERVE_OR_UNCERTAIN_INCOME_CAP",
}

CAPS: dict[str, tuple[int, int, bool]] = {
    "HORIZON_2_TO_5_CAP": (2500, 6000, False),
    "HIGH_LIQUIDITY_CAP": (3500, 5000, False),
    "LOW_LOSS_CAPACITY_CAP": (2500, 6500, False),
    "LOW_LOSS_TOLERANCE_CAP": (2500, 6500, False),
    "PARTIAL_RESERVE_OR_UNCERTAIN_INCOME_CAP": (6000, 0, False),
}


def build_portfolio_model(
    questionnaire: ProfileQuestionnaire,
) -> PortfolioBuilderResult:
    """Build an explainable educational portfolio model from questionnaire data."""
    normalized = _normalize_questionnaire(questionnaire)
    effects = _answer_effects(normalized)
    dimension_assessments = _dimension_assessments(effects)
    warnings = _warning_reasons(effects)
    triggered_blockers = _triggered_blockers(normalized, effects)
    triggered_caps = _triggered_caps(normalized, effects)
    reasons = _rule_reasons(
        tuple(effect.rule_id for effect in effects)
        + tuple(item.rule_id for item in triggered_blockers)
        + tuple(item.rule_id for item in triggered_caps)
    )

    if triggered_blockers:
        return PortfolioBuilderResult(
            normalized_answers=normalized,
            dimension_assessments=dimension_assessments,
            triggered_blockers=triggered_blockers,
            triggered_caps=triggered_caps,
            warnings=warnings,
            profile_label="No long-term market portfolio generated",
            archetype_id=None,
            allocation_ranges=(),
            selected_allocation=None,
            proposed_instruments=(),
            alternative_instruments=(),
            reasons=reasons,
            can_apply=False,
        )

    archetype_id, archetype_reasons = _select_archetype(
        dimension_assessments,
        triggered_caps,
    )
    allocation = base_allocation(archetype_id)
    allocation_reasons: list[RuleReason] = []
    if _should_include_gold(normalized, archetype_id, triggered_caps):
        allocation = apply_gold_allocation(allocation, archetype_id)
        allocation_reasons.append(_rule_reason("OPTIONAL_GOLD_DIVERSIFIER_SELECTED"))

    crypto_forced_to_zero = _crypto_forced_to_zero(triggered_caps)
    if normalized.crypto_preference != "no_crypto" and crypto_forced_to_zero:
        allocation_reasons.append(_rule_reason("CRYPTO_FORCED_TO_ZERO"))
    crypto_before = allocation.get("bitcoin", 0) + allocation.get("ethereum", 0)
    allocation = apply_crypto_allocation(
        allocation,
        archetype_id,
        normalized.crypto_preference,
        crypto_forced_to_zero=crypto_forced_to_zero,
    )
    crypto_after = allocation.get("bitcoin", 0) + allocation.get("ethereum", 0)
    if crypto_after > crypto_before:
        allocation_reasons.append(_rule_reason("CRYPTO_ALLOCATION_SELECTED"))

    validate_allocation_total(allocation)
    selected_allocation = tuple(
        AllocationEntry(bucket=bucket, weight_bps=weight_bps)
        for bucket, weight_bps in nonzero_allocation(allocation).items()
    )
    ranges = _allocation_ranges(archetype_id)
    if normalized.product_preference == "index_mutual_funds_only":
        alternatives = reference_fund_candidates(nonzero_allocation(allocation))
        warnings = warnings + (_rule_reason("MUTUAL_FUND_HISTORY_UNAVAILABLE"),)
        return PortfolioBuilderResult(
            normalized_answers=normalized,
            dimension_assessments=dimension_assessments,
            triggered_blockers=triggered_blockers,
            triggered_caps=triggered_caps,
            warnings=warnings,
            profile_label=ARCHETYPES[archetype_id].label,
            archetype_id=archetype_id,
            allocation_ranges=ranges,
            selected_allocation=selected_allocation,
            proposed_instruments=(),
            alternative_instruments=alternatives,
            reasons=reasons + tuple(archetype_reasons) + tuple(allocation_reasons),
            can_apply=False,
        )

    proposed, alternatives = select_instruments(
        nonzero_allocation(allocation),
        normalized.product_preference,
    )
    return PortfolioBuilderResult(
        normalized_answers=normalized,
        dimension_assessments=dimension_assessments,
        triggered_blockers=triggered_blockers,
        triggered_caps=triggered_caps,
        warnings=warnings,
        profile_label=ARCHETYPES[archetype_id].label,
        archetype_id=archetype_id,
        allocation_ranges=ranges,
        selected_allocation=selected_allocation,
        proposed_instruments=proposed,
        alternative_instruments=alternatives,
        reasons=reasons + tuple(archetype_reasons) + tuple(allocation_reasons),
        can_apply=True,
    )


def _normalize_questionnaire(
    questionnaire: ProfileQuestionnaire,
) -> ProfileQuestionnaire:
    return ProfileQuestionnaire(
        goal=questionnaire.goal,
        time_horizon=questionnaire.time_horizon,
        liquidity_timing=questionnaire.liquidity_timing,
        emergency_reserve=questionnaire.emergency_reserve,
        income_stability=questionnaire.income_stability,
        known_expense=questionnaire.known_expense,
        loss_capacity=questionnaire.loss_capacity,
        loss_reaction=questionnaire.loss_reaction,
        experience=questionnaire.experience,
        contribution_pattern=questionnaire.contribution_pattern,
        product_preference=questionnaire.product_preference,
        broad_diversified_only=questionnaire.broad_diversified_only,
        exclude_thematic_sector=(
            questionnaire.exclude_thematic_sector
            or questionnaire.broad_diversified_only
        ),
        crypto_preference=questionnaire.crypto_preference,
    )


def _answer_effects(questionnaire: ProfileQuestionnaire) -> tuple[AnswerEffect, ...]:
    values = {
        "goal": questionnaire.goal,
        "time_horizon": questionnaire.time_horizon,
        "liquidity_timing": questionnaire.liquidity_timing,
        "emergency_reserve": questionnaire.emergency_reserve,
        "income_stability": questionnaire.income_stability,
        "known_expense": questionnaire.known_expense,
        "loss_capacity": questionnaire.loss_capacity,
        "loss_reaction": questionnaire.loss_reaction,
        "experience": questionnaire.experience,
        "contribution_pattern": questionnaire.contribution_pattern,
        "product_preference": questionnaire.product_preference,
        "crypto_preference": questionnaire.crypto_preference,
    }
    return tuple(
        effect
        for effect in ANSWER_EFFECTS
        if values.get(effect.question) == effect.answer
    )


def _dimension_assessments(
    effects: tuple[AnswerEffect, ...],
) -> tuple[DimensionAssessment, ...]:
    capacity = _minimum_level(
        [effect.capacity for effect in effects if effect.capacity is not None],
        default="moderate",
    )
    tolerance = _minimum_level(
        [effect.tolerance for effect in effects if effect.tolerance is not None],
        default="moderate",
    )
    liquidity = _maximum_level(
        [effect.liquidity for effect in effects if effect.liquidity is not None],
        default="moderate",
    )
    experience = _maximum_level(
        [effect.experience for effect in effects if effect.experience is not None],
        default="moderate",
    )
    return (
        DimensionAssessment(
            "risk_capacity",
            capacity,
            _dimension_description("risk capacity", capacity),
            _dimension_rule_ids(effects, "capacity"),
        ),
        DimensionAssessment(
            "risk_tolerance",
            tolerance,
            _dimension_description("risk tolerance", tolerance),
            _dimension_rule_ids(effects, "tolerance"),
        ),
        DimensionAssessment(
            "liquidity_need",
            liquidity,
            _dimension_description("liquidity need", liquidity),
            _dimension_rule_ids(effects, "liquidity"),
        ),
        DimensionAssessment(
            "experience_level",
            experience,
            _dimension_description("experience", experience),
            _dimension_rule_ids(effects, "experience"),
        ),
    )


def _triggered_blockers(
    questionnaire: ProfileQuestionnaire,
    effects: tuple[AnswerEffect, ...],
) -> tuple[ConstraintTrigger, ...]:
    rule_ids = {
        effect.rule_id for effect in effects if effect.rule_id in BLOCKER_RULE_IDS
    }
    if (
        questionnaire.emergency_reserve == "none"
        and questionnaire.income_stability == "uncertain"
    ):
        rule_ids.add("NO_RESERVE_UNSTABLE_INCOME_BLOCKER")
    if (
        questionnaire.loss_capacity == "major_harm"
        and questionnaire.loss_reaction == "sell_most"
    ):
        rule_ids.add("SEVERE_CAPACITY_TOLERANCE_BLOCKER")
    return tuple(_constraint(rule_id) for rule_id in sorted(rule_ids))


def _triggered_caps(
    questionnaire: ProfileQuestionnaire,
    effects: tuple[AnswerEffect, ...],
) -> tuple[ConstraintTrigger, ...]:
    rule_ids = {
        effect.rule_id
        for effect in effects
        if effect.rule_id in RESTRICTIVE_CAP_RULE_IDS
    }
    if (
        questionnaire.emergency_reserve == "partial"
        or questionnaire.income_stability == "uncertain"
    ):
        rule_ids.add("PARTIAL_RESERVE_OR_UNCERTAIN_INCOME_CAP")
    return tuple(_constraint(rule_id) for rule_id in sorted(rule_ids))


def _select_archetype(
    dimensions: tuple[DimensionAssessment, ...],
    caps: tuple[ConstraintTrigger, ...],
) -> tuple[ArchetypeId, list[RuleReason]]:
    dimension_by_name = {dimension.name: dimension for dimension in dimensions}
    capacity = dimension_by_name["risk_capacity"].level
    tolerance = dimension_by_name["risk_tolerance"].level
    selected_level = LEVEL_BY_SCORE[min(LEVEL_ORDER[capacity], LEVEL_ORDER[tolerance])]
    archetype_id = ARCHETYPE_BY_LEVEL[selected_level]
    reasons = [_rule_reason("ARCHETYPE_SELECTED")]
    for candidate in reversed(
        ARCHETYPE_ORDER[: ARCHETYPE_ORDER.index(archetype_id) + 1]
    ):
        if _archetype_satisfies_caps(candidate, caps):
            if candidate != archetype_id:
                reasons.append(_rule_reason("ARCHETYPE_DOWNGRADED_BY_CAP"))
            return candidate, reasons
    return "capital_preservation", reasons + [
        _rule_reason("ARCHETYPE_DOWNGRADED_BY_CAP")
    ]


def _archetype_satisfies_caps(
    archetype_id: ArchetypeId,
    caps: tuple[ConstraintTrigger, ...],
) -> bool:
    allocation = ARCHETYPES[archetype_id].allocation_bps
    equity = allocation["global_equity"]
    defensive = allocation["global_bonds"] + allocation["short_defensive_bonds"]
    return all(
        (cap.max_equity_bps is None or equity <= cap.max_equity_bps)
        and (cap.min_defensive_bps is None or defensive >= cap.min_defensive_bps)
        for cap in caps
    )


def _should_include_gold(
    questionnaire: ProfileQuestionnaire,
    archetype_id: ArchetypeId,
    caps: tuple[ConstraintTrigger, ...],
) -> bool:
    if questionnaire.broad_diversified_only:
        return False
    if questionnaire.product_preference == "index_mutual_funds_only":
        return False
    if archetype_id not in {"cautious", "balanced", "growth", "high_growth"}:
        return False
    if archetype_id == "cautious" and any(
        cap.rule_id == "LOW_LOSS_CAPACITY_CAP" for cap in caps
    ):
        return False
    return questionnaire.goal in {"capital_preservation", "learning"}


def _crypto_forced_to_zero(caps: tuple[ConstraintTrigger, ...]) -> bool:
    return any(not cap.crypto_allowed for cap in caps)


def _allocation_ranges(archetype_id: ArchetypeId) -> tuple[AllocationRange, ...]:
    return tuple(
        AllocationRange(bucket=bucket, minimum_bps=minimum, maximum_bps=maximum)
        for bucket, (minimum, maximum) in ARCHETYPES[archetype_id].ranges_bps.items()
    )


def _warning_reasons(effects: tuple[AnswerEffect, ...]) -> tuple[RuleReason, ...]:
    return tuple(_rule_reason(effect.rule_id) for effect in effects if effect.warning)


def _rule_reasons(rule_ids: tuple[str, ...]) -> tuple[RuleReason, ...]:
    seen: set[str] = set()
    reasons: list[RuleReason] = []
    for rule_id in rule_ids:
        if rule_id in seen:
            continue
        seen.add(rule_id)
        reasons.append(_rule_reason(rule_id))
    return tuple(reasons)


def _rule_reason(rule_id: str) -> RuleReason:
    definition = RULE_COPY[rule_id]
    return RuleReason(
        rule_id=definition.rule_id,
        title=definition.title,
        explanation=definition.explanation,
    )


def _constraint(rule_id: str) -> ConstraintTrigger:
    definition = RULE_COPY[rule_id]
    cap = CAPS.get(rule_id)
    if cap is None:
        return ConstraintTrigger(
            rule_id=rule_id,
            title=definition.title,
            explanation=definition.explanation,
        )
    return ConstraintTrigger(
        rule_id=rule_id,
        title=definition.title,
        explanation=definition.explanation,
        max_equity_bps=cap[0],
        min_defensive_bps=cap[1],
        crypto_allowed=cap[2],
    )


def _minimum_level(
    values: list[DimensionLevel],
    *,
    default: DimensionLevel,
) -> DimensionLevel:
    if not values:
        return default
    return LEVEL_BY_SCORE[min(LEVEL_ORDER[value] for value in values)]


def _maximum_level(
    values: list[DimensionLevel],
    *,
    default: DimensionLevel,
) -> DimensionLevel:
    if not values:
        return default
    return LEVEL_BY_SCORE[max(LEVEL_ORDER[value] for value in values)]


def _dimension_rule_ids(
    effects: tuple[AnswerEffect, ...],
    attribute: str,
) -> tuple[str, ...]:
    return tuple(
        effect.rule_id for effect in effects if getattr(effect, attribute) is not None
    )


def _dimension_description(name: str, level: DimensionLevel) -> str:
    return f"{name.title()} assessed as {level.replace('_', ' ')} from the answers."
