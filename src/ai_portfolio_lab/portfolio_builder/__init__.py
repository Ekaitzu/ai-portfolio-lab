"""Educational profile-based portfolio builder."""

from ai_portfolio_lab.portfolio_builder.builder import build_portfolio_model
from ai_portfolio_lab.portfolio_builder.decision_table import (
    ANSWER_EFFECTS,
    ARCHETYPES,
)
from ai_portfolio_lab.portfolio_builder.models import (
    BUILDER_VERSION,
    CATALOG_VERSION,
    RULE_SET_VERSION,
    AllocationEntry,
    AllocationRange,
    ConstraintTrigger,
    DimensionAssessment,
    InstrumentCandidate,
    PortfolioBuilderResult,
    ProfileQuestionnaire,
    RuleReason,
)

__all__ = [
    "ANSWER_EFFECTS",
    "ARCHETYPES",
    "BUILDER_VERSION",
    "CATALOG_VERSION",
    "RULE_SET_VERSION",
    "AllocationEntry",
    "AllocationRange",
    "ConstraintTrigger",
    "DimensionAssessment",
    "InstrumentCandidate",
    "PortfolioBuilderResult",
    "ProfileQuestionnaire",
    "RuleReason",
    "build_portfolio_model",
]
