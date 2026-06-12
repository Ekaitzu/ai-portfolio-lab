"""Asset metadata endpoints."""

from fastapi import APIRouter

from ai_portfolio_lab.data import DEFAULT_ASSETS
from backend.api.schemas.common import AssetsResponse

router = APIRouter(tags=["assets"])


@router.get("/assets", response_model=AssetsResponse)
def get_assets() -> AssetsResponse:
    """Return selectable default example assets."""
    return AssetsResponse(assets=list(DEFAULT_ASSETS))
