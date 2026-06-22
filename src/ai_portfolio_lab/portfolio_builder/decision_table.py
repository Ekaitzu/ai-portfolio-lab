"""Auditable decision tables for the educational portfolio builder."""

from __future__ import annotations

from dataclasses import dataclass

from ai_portfolio_lab.portfolio_builder.models import (
    ArchetypeId,
    DimensionLevel,
    ExposureBucket,
)

LEVEL_ORDER: dict[DimensionLevel, int] = {
    "very_low": 0,
    "low": 1,
    "moderate": 2,
    "high": 3,
    "very_high": 4,
}
LEVEL_BY_SCORE = {score: level for level, score in LEVEL_ORDER.items()}


@dataclass(frozen=True)
class AnswerEffect:
    """One deterministic questionnaire answer effect."""

    question: str
    answer: str
    rule_id: str
    capacity: DimensionLevel | None = None
    tolerance: DimensionLevel | None = None
    liquidity: DimensionLevel | None = None
    experience: DimensionLevel | None = None
    warning: str | None = None


@dataclass(frozen=True)
class RuleDefinition:
    """Human-readable copy for a named rule."""

    rule_id: str
    title: str
    explanation: str


@dataclass(frozen=True)
class ArchetypeDefinition:
    """Allocation archetype definition in integer basis points."""

    archetype_id: ArchetypeId
    label: str
    explanation: str
    allocation_bps: dict[ExposureBucket, int]
    ranges_bps: dict[ExposureBucket, tuple[int, int]]


ANSWER_EFFECTS: tuple[AnswerEffect, ...] = (
    AnswerEffect("goal", "long_term_wealth", "GOAL_LONG_TERM_WEALTH"),
    AnswerEffect("goal", "retirement", "GOAL_RETIREMENT"),
    AnswerEffect(
        "goal",
        "home_purchase",
        "GOAL_HOME_PURCHASE_WARNING",
        warning=(
            "Money needed for a home purchase may require liquidity rather than "
            "long-term market exposure."
        ),
    ),
    AnswerEffect(
        "goal",
        "capital_preservation",
        "GOAL_CAPITAL_PRESERVATION",
        tolerance="low",
        warning="Capital-preservation goals can conflict with volatile assets.",
    ),
    AnswerEffect("goal", "future_income", "GOAL_FUTURE_INCOME"),
    AnswerEffect(
        "goal",
        "learning",
        "GOAL_LEARNING_EXPERIMENTATION",
        warning="Learning models should use money the user can afford to put at risk.",
    ),
    AnswerEffect(
        "time_horizon",
        "under_2",
        "HORIZON_UNDER_2_BLOCKER",
        capacity="very_low",
        liquidity="very_high",
    ),
    AnswerEffect(
        "time_horizon",
        "2_to_5",
        "HORIZON_2_TO_5_CAP",
        capacity="low",
        liquidity="high",
    ),
    AnswerEffect(
        "time_horizon",
        "5_to_10",
        "HORIZON_MEDIUM",
        capacity="moderate",
        liquidity="moderate",
    ),
    AnswerEffect(
        "time_horizon",
        "10_to_20",
        "HORIZON_LONG",
        capacity="high",
        liquidity="low",
    ),
    AnswerEffect(
        "time_horizon",
        "over_20",
        "HORIZON_VERY_LONG",
        capacity="very_high",
        liquidity="low",
    ),
    AnswerEffect(
        "liquidity_timing",
        "under_2",
        "LIQUIDITY_UNDER_2_BLOCKER",
        capacity="very_low",
        liquidity="very_high",
    ),
    AnswerEffect(
        "liquidity_timing",
        "2_to_5",
        "HIGH_LIQUIDITY_CAP",
        capacity="low",
        liquidity="high",
    ),
    AnswerEffect(
        "liquidity_timing",
        "over_5",
        "LIQUIDITY_OVER_5",
        capacity="moderate",
        liquidity="moderate",
    ),
    AnswerEffect(
        "liquidity_timing",
        "unlikely",
        "LOW_LIQUIDITY_NEED",
        capacity="very_high",
        liquidity="low",
    ),
    AnswerEffect(
        "emergency_reserve",
        "none",
        "NO_EMERGENCY_RESERVE_WARNING",
        capacity="low",
        liquidity="high",
        warning="A separate emergency reserve is usually important before risk assets.",
    ),
    AnswerEffect(
        "emergency_reserve",
        "partial",
        "PARTIAL_RESERVE_WARNING",
        capacity="moderate",
        liquidity="moderate",
        warning="A partial reserve may limit how much market risk is practical.",
    ),
    AnswerEffect(
        "emergency_reserve",
        "adequate",
        "RESERVE_SUPPORTS_CAPACITY",
        capacity="moderate",
        liquidity="low",
    ),
    AnswerEffect(
        "emergency_reserve",
        "strong",
        "STRONG_RESERVE_SUPPORTS_CAPACITY",
        capacity="very_high",
        liquidity="low",
    ),
    AnswerEffect(
        "income_stability",
        "uncertain",
        "UNCERTAIN_INCOME_WARNING",
        capacity="low",
        liquidity="high",
        warning="Uncertain income can increase the need for accessible reserves.",
    ),
    AnswerEffect(
        "income_stability",
        "moderately_stable",
        "MODERATE_INCOME_STABILITY",
        capacity="moderate",
        liquidity="moderate",
    ),
    AnswerEffect(
        "income_stability",
        "stable",
        "STABLE_INCOME",
        capacity="moderate",
        liquidity="low",
    ),
    AnswerEffect(
        "income_stability",
        "highly_stable_with_buffer",
        "HIGH_STABLE_INCOME_WITH_BUFFER",
        capacity="very_high",
        liquidity="low",
    ),
    AnswerEffect(
        "known_expense",
        "required_soon",
        "KNOWN_NEAR_TERM_EXPENSE_BLOCKER",
        capacity="very_low",
        liquidity="very_high",
    ),
    AnswerEffect(
        "known_expense",
        "possible",
        "POSSIBLE_MAJOR_EXPENSE_WARNING",
        capacity="moderate",
        liquidity="moderate",
        warning="A possible major expense can limit practical risk capacity.",
    ),
    AnswerEffect(
        "known_expense",
        "not_expected",
        "NO_NEAR_TERM_EXPENSE",
        capacity="very_high",
        liquidity="low",
    ),
    AnswerEffect(
        "loss_capacity",
        "major_harm",
        "LOW_LOSS_CAPACITY_CAP",
        capacity="very_low",
    ),
    AnswerEffect(
        "loss_capacity",
        "difficult_manageable",
        "LIMITED_LOSS_CAPACITY",
        capacity="low",
    ),
    AnswerEffect(
        "loss_capacity",
        "uncomfortable",
        "MODERATE_LOSS_CAPACITY",
        capacity="moderate",
    ),
    AnswerEffect(
        "loss_capacity",
        "manageable",
        "HIGH_LOSS_CAPACITY",
        capacity="very_high",
    ),
    AnswerEffect(
        "loss_reaction",
        "sell_most",
        "LOW_LOSS_TOLERANCE_CAP",
        tolerance="very_low",
    ),
    AnswerEffect(
        "loss_reaction",
        "reduce_risk",
        "LOW_TOLERANCE",
        tolerance="low",
    ),
    AnswerEffect(
        "loss_reaction",
        "wait",
        "MODERATE_TOLERANCE",
        tolerance="moderate",
    ),
    AnswerEffect(
        "loss_reaction",
        "continue_contributions",
        "HIGH_TOLERANCE",
        tolerance="high",
    ),
    AnswerEffect(
        "loss_reaction",
        "consider_adding",
        "VERY_HIGH_TOLERANCE",
        tolerance="very_high",
    ),
    AnswerEffect(
        "experience",
        "none",
        "BEGINNER_EXPLANATION_MODE",
        experience="very_low",
    ),
    AnswerEffect(
        "experience",
        "basic_index_funds",
        "BASIC_INDEX_FUND_EXPERIENCE",
        experience="low",
    ),
    AnswerEffect(
        "experience",
        "diversified_portfolios",
        "DIVERSIFIED_PORTFOLIO_EXPERIENCE",
        experience="moderate",
    ),
    AnswerEffect(
        "experience",
        "bonds_factors_strategies",
        "ADVANCED_PRODUCT_EXPERIENCE",
        experience="high",
    ),
    AnswerEffect(
        "experience",
        "advanced",
        "ADVANCED_EXPERIENCE",
        experience="very_high",
    ),
    AnswerEffect("contribution_pattern", "one_time", "ONE_TIME_CONTRIBUTION"),
    AnswerEffect("contribution_pattern", "monthly", "MONTHLY_CONTRIBUTIONS"),
    AnswerEffect("contribution_pattern", "irregular", "IRREGULAR_CONTRIBUTIONS"),
    AnswerEffect("contribution_pattern", "combination", "COMBINED_CONTRIBUTIONS"),
    AnswerEffect(
        "product_preference",
        "index_mutual_funds_only",
        "MUTUAL_FUND_ONLY_PREFERENCE",
    ),
    AnswerEffect(
        "product_preference",
        "ucits_etfs_only",
        "UCITS_ETF_PREFERENCE",
    ),
    AnswerEffect("product_preference", "either", "EITHER_VEHICLE_PREFERENCE"),
    AnswerEffect("product_preference", "no_preference", "NO_VEHICLE_PREFERENCE"),
    AnswerEffect(
        "crypto_preference",
        "no_crypto",
        "CRYPTO_EXCLUDED_BY_USER",
    ),
    AnswerEffect(
        "crypto_preference",
        "bitcoin_only",
        "CRYPTO_BITCOIN_OPT_IN",
    ),
    AnswerEffect(
        "crypto_preference",
        "bitcoin_and_ethereum",
        "CRYPTO_BITCOIN_ETHEREUM_OPT_IN",
    ),
)

RULE_COPY: dict[str, RuleDefinition] = {
    effect.rule_id: RuleDefinition(
        effect.rule_id,
        effect.rule_id.replace("_", " ").title(),
        effect.warning or "This answer contributed to the educational profile.",
    )
    for effect in ANSWER_EFFECTS
}
RULE_COPY.update(
    {
        "NO_RESERVE_UNSTABLE_INCOME_BLOCKER": RuleDefinition(
            "NO_RESERVE_UNSTABLE_INCOME_BLOCKER",
            "No reserve and uncertain income",
            "No emergency reserve combined with uncertain income blocks a "
            "long-term market portfolio model.",
        ),
        "SEVERE_CAPACITY_TOLERANCE_BLOCKER": RuleDefinition(
            "SEVERE_CAPACITY_TOLERANCE_BLOCKER",
            "Severe capacity and tolerance limitation",
            "Major financial harm plus a likely sell-most reaction blocks a "
            "long-term market portfolio model.",
        ),
        "PARTIAL_RESERVE_OR_UNCERTAIN_INCOME_CAP": RuleDefinition(
            "PARTIAL_RESERVE_OR_UNCERTAIN_INCOME_CAP",
            "Reserve or income cap",
            "Partial reserves or uncertain income cap the educational equity "
            "allocation.",
        ),
        "ARCHETYPE_SELECTED": RuleDefinition(
            "ARCHETYPE_SELECTED",
            "Archetype selected",
            "The lower of risk capacity and risk tolerance selected the initial "
            "archetype.",
        ),
        "ARCHETYPE_DOWNGRADED_BY_CAP": RuleDefinition(
            "ARCHETYPE_DOWNGRADED_BY_CAP",
            "Archetype downgraded by cap",
            "A hard allocation cap required a more defensive archetype.",
        ),
        "OPTIONAL_GOLD_DIVERSIFIER_SELECTED": RuleDefinition(
            "OPTIONAL_GOLD_DIVERSIFIER_SELECTED",
            "Optional gold diversifier selected",
            "Gold was included as a small optional diversifier. It can fall in "
            "value and is not guaranteed protection.",
        ),
        "CRYPTO_FORCED_TO_ZERO": RuleDefinition(
            "CRYPTO_FORCED_TO_ZERO",
            "Crypto forced to zero",
            "A restrictive rule removed crypto despite the opt-in preference.",
        ),
        "CRYPTO_ALLOCATION_SELECTED": RuleDefinition(
            "CRYPTO_ALLOCATION_SELECTED",
            "Optional crypto allocation selected",
            "Crypto was included only because the user explicitly opted in.",
        ),
        "MUTUAL_FUND_HISTORY_UNAVAILABLE": RuleDefinition(
            "MUTUAL_FUND_HISTORY_UNAVAILABLE",
            "Mutual-fund exact history unavailable",
            "The catalog includes reference mutual funds, but exact supported "
            "histories are unavailable for simulation.",
        ),
    }
)

ARCHETYPES: dict[ArchetypeId, ArchetypeDefinition] = {
    "capital_preservation": ArchetypeDefinition(
        "capital_preservation",
        "Capital preservation oriented",
        "A defensive educational model with limited market exposure.",
        {
            "global_equity": 1000,
            "global_bonds": 3000,
            "short_defensive_bonds": 6000,
            "gold": 0,
            "bitcoin": 0,
            "ethereum": 0,
        },
        {
            "global_equity": (0, 1500),
            "global_bonds": (2000, 4000),
            "short_defensive_bonds": (4500, 7500),
            "gold": (0, 500),
            "bitcoin": (0, 0),
            "ethereum": (0, 0),
        },
    ),
    "cautious": ArchetypeDefinition(
        "cautious",
        "Cautious",
        "An educational model that keeps a large defensive allocation.",
        {
            "global_equity": 3000,
            "global_bonds": 4500,
            "short_defensive_bonds": 2500,
            "gold": 0,
            "bitcoin": 0,
            "ethereum": 0,
        },
        {
            "global_equity": (2000, 3500),
            "global_bonds": (3500, 5500),
            "short_defensive_bonds": (1500, 3500),
            "gold": (0, 1000),
            "bitcoin": (0, 0),
            "ethereum": (0, 0),
        },
    ),
    "balanced": ArchetypeDefinition(
        "balanced",
        "Balanced",
        "An educational model balancing growth assets and defensive assets.",
        {
            "global_equity": 5500,
            "global_bonds": 3500,
            "short_defensive_bonds": 1000,
            "gold": 0,
            "bitcoin": 0,
            "ethereum": 0,
        },
        {
            "global_equity": (4500, 6000),
            "global_bonds": (2500, 4000),
            "short_defensive_bonds": (500, 2000),
            "gold": (0, 1000),
            "bitcoin": (0, 200),
            "ethereum": (0, 200),
        },
    ),
    "growth": ArchetypeDefinition(
        "growth",
        "Growth",
        "An educational model with a high global equity allocation.",
        {
            "global_equity": 8000,
            "global_bonds": 1700,
            "short_defensive_bonds": 300,
            "gold": 0,
            "bitcoin": 0,
            "ethereum": 0,
        },
        {
            "global_equity": (7000, 8500),
            "global_bonds": (1000, 2500),
            "short_defensive_bonds": (0, 1000),
            "gold": (0, 1000),
            "bitcoin": (0, 300),
            "ethereum": (0, 300),
        },
    ),
    "high_growth": ArchetypeDefinition(
        "high_growth",
        "High-growth",
        "An educational model dominated by global equity exposure.",
        {
            "global_equity": 9000,
            "global_bonds": 1000,
            "short_defensive_bonds": 0,
            "gold": 0,
            "bitcoin": 0,
            "ethereum": 0,
        },
        {
            "global_equity": (8500, 9500),
            "global_bonds": (0, 1000),
            "short_defensive_bonds": (0, 1000),
            "gold": (0, 500),
            "bitcoin": (0, 500),
            "ethereum": (0, 500),
        },
    ),
}

ARCHETYPE_BY_LEVEL: dict[DimensionLevel, ArchetypeId] = {
    "very_low": "capital_preservation",
    "low": "cautious",
    "moderate": "balanced",
    "high": "growth",
    "very_high": "high_growth",
}

ARCHETYPE_ORDER: tuple[ArchetypeId, ...] = (
    "capital_preservation",
    "cautious",
    "balanced",
    "growth",
    "high_growth",
)

CRYPTO_CAP_BPS: dict[ArchetypeId, int] = {
    "capital_preservation": 0,
    "cautious": 0,
    "balanced": 200,
    "growth": 300,
    "high_growth": 500,
}

GOLD_BPS_BY_ARCHETYPE: dict[ArchetypeId, int] = {
    "cautious": 500,
    "balanced": 500,
    "growth": 500,
    "high_growth": 300,
}
