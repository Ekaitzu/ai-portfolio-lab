"""Health endpoint."""

from fastapi import APIRouter

from ai_portfolio_lab.core import APP_NAME, APP_VERSION
from ai_portfolio_lab.engine_metadata import (
    CURRENCY_POLICY_VERSION,
    FINANCIAL_ENGINE_VERSION,
    FORMULA_SPEC_VERSION,
    INFLATION_POLICY_VERSION,
    PRICE_POLICY_VERSION,
)
from backend.api.schemas.common import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def get_health() -> HealthResponse:
    """Return API health and version metadata."""
    return HealthResponse(
        name=APP_NAME,
        version=APP_VERSION,
        status="ok",
        financial_engine_version=FINANCIAL_ENGINE_VERSION,
        formula_spec_version=FORMULA_SPEC_VERSION,
        price_policy_version=PRICE_POLICY_VERSION,
        currency_policy_version=CURRENCY_POLICY_VERSION,
        inflation_policy_version=INFLATION_POLICY_VERSION,
    )
