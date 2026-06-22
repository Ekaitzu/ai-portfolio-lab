"""Educational portfolio-builder endpoints."""

from fastapi import APIRouter

from ai_portfolio_lab.portfolio_builder import (
    PortfolioBuilderResult,
    ProfileQuestionnaire,
    build_portfolio_model,
)
from backend.api.errors import (
    KNOWN_DOMAIN_ERRORS,
    InvalidGeneratedAllocationError,
    NoEligibleInstrumentForExposureError,
    bad_request_from_exception,
)
from backend.api.schemas.portfolio_builder import (
    AllocationEntryResponse,
    AllocationRangeResponse,
    ConstraintResponse,
    DimensionAssessmentResponse,
    InstrumentCandidateResponse,
    PortfolioBuilderRequest,
    PortfolioBuilderResponse,
    RuleReasonResponse,
)

router = APIRouter(tags=["portfolio-builder"])


@router.post(
    "/portfolio-builder/build",
    response_model=PortfolioBuilderResponse,
)
def build_portfolio_endpoint(
    request: PortfolioBuilderRequest,
) -> PortfolioBuilderResponse:
    """Build an educational illustrative portfolio model."""
    try:
        result = build_portfolio_model(
            ProfileQuestionnaire(
                goal=request.goal,
                time_horizon=request.time_horizon,
                liquidity_timing=request.liquidity_timing,
                emergency_reserve=request.emergency_reserve,
                income_stability=request.income_stability,
                known_expense=request.known_expense,
                loss_capacity=request.loss_capacity,
                loss_reaction=request.loss_reaction,
                experience=request.experience,
                contribution_pattern=request.contribution_pattern,
                product_preference=request.product_preference,
                broad_diversified_only=request.broad_diversified_only,
                exclude_thematic_sector=request.exclude_thematic_sector,
                crypto_preference=request.crypto_preference,
            )
        )
        return _builder_response(result)
    except ValueError as exc:
        message = str(exc)
        if "No eligible instrument" in message:
            raise bad_request_from_exception(
                NoEligibleInstrumentForExposureError(message)
            ) from exc
        if "Allocation" in message:
            raise bad_request_from_exception(
                InvalidGeneratedAllocationError(message)
            ) from exc
        raise bad_request_from_exception(exc) from exc
    except KNOWN_DOMAIN_ERRORS as exc:
        raise bad_request_from_exception(exc) from exc


def _builder_response(result: PortfolioBuilderResult) -> PortfolioBuilderResponse:
    return PortfolioBuilderResponse(
        normalized_answers=PortfolioBuilderRequest(
            goal=result.normalized_answers.goal,
            time_horizon=result.normalized_answers.time_horizon,
            liquidity_timing=result.normalized_answers.liquidity_timing,
            emergency_reserve=result.normalized_answers.emergency_reserve,
            income_stability=result.normalized_answers.income_stability,
            known_expense=result.normalized_answers.known_expense,
            loss_capacity=result.normalized_answers.loss_capacity,
            loss_reaction=result.normalized_answers.loss_reaction,
            experience=result.normalized_answers.experience,
            contribution_pattern=result.normalized_answers.contribution_pattern,
            product_preference=result.normalized_answers.product_preference,
            broad_diversified_only=result.normalized_answers.broad_diversified_only,
            exclude_thematic_sector=result.normalized_answers.exclude_thematic_sector,
            crypto_preference=result.normalized_answers.crypto_preference,
        ),
        dimension_assessments=[
            DimensionAssessmentResponse(
                name=item.name,
                level=item.level,
                description=item.description,
                rule_ids=list(item.rule_ids),
            )
            for item in result.dimension_assessments
        ],
        triggered_blockers=[
            ConstraintResponse(
                rule_id=item.rule_id,
                title=item.title,
                explanation=item.explanation,
                max_equity_bps=item.max_equity_bps,
                min_defensive_bps=item.min_defensive_bps,
                crypto_allowed=item.crypto_allowed,
            )
            for item in result.triggered_blockers
        ],
        triggered_caps=[
            ConstraintResponse(
                rule_id=item.rule_id,
                title=item.title,
                explanation=item.explanation,
                max_equity_bps=item.max_equity_bps,
                min_defensive_bps=item.min_defensive_bps,
                crypto_allowed=item.crypto_allowed,
            )
            for item in result.triggered_caps
        ],
        warnings=[
            RuleReasonResponse(
                rule_id=item.rule_id,
                title=item.title,
                explanation=item.explanation,
            )
            for item in result.warnings
        ],
        profile_label=result.profile_label,
        archetype_id=result.archetype_id,
        allocation_ranges=[
            AllocationRangeResponse(
                bucket=item.bucket,
                minimum_bps=item.minimum_bps,
                maximum_bps=item.maximum_bps,
            )
            for item in result.allocation_ranges
        ],
        selected_allocation_bps=(
            None
            if result.selected_allocation is None
            else [
                AllocationEntryResponse(
                    bucket=item.bucket,
                    weight_bps=item.weight_bps,
                )
                for item in result.selected_allocation
            ]
        ),
        proposed_instruments=[
            InstrumentCandidateResponse(
                instrument_id=item.instrument_id,
                exposure_bucket=item.exposure_bucket,
                exposure_id=item.exposure_id,
                legal_name=item.legal_name,
                short_name=item.short_name,
                isin=item.isin,
                vehicle_type=item.vehicle_type,
                ongoing_cost_percent=item.ongoing_cost_percent,
                available_for_simulation=item.available_for_simulation,
                exact_history=item.exact_history,
                preference_match=item.preference_match,
                reason=item.reason,
            )
            for item in result.proposed_instruments
        ],
        alternative_instruments=[
            InstrumentCandidateResponse(
                instrument_id=item.instrument_id,
                exposure_bucket=item.exposure_bucket,
                exposure_id=item.exposure_id,
                legal_name=item.legal_name,
                short_name=item.short_name,
                isin=item.isin,
                vehicle_type=item.vehicle_type,
                ongoing_cost_percent=item.ongoing_cost_percent,
                available_for_simulation=item.available_for_simulation,
                exact_history=item.exact_history,
                preference_match=item.preference_match,
                reason=item.reason,
            )
            for item in result.alternative_instruments
        ],
        reasons=[
            RuleReasonResponse(
                rule_id=item.rule_id,
                title=item.title,
                explanation=item.explanation,
            )
            for item in result.reasons
        ],
        can_apply=result.can_apply,
        builder_version=result.builder_version,
        rule_set_version=result.rule_set_version,
        catalog_version=result.catalog_version,
        catalog_verified_at=result.catalog_verified_at,
    )
