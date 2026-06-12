"""Health endpoint."""

from fastapi import APIRouter

from ai_portfolio_lab.core import APP_NAME, APP_VERSION
from backend.api.schemas.common import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def get_health() -> HealthResponse:
    """Return API health and version metadata."""
    return HealthResponse(name=APP_NAME, version=APP_VERSION, status="ok")
