"""Asset metadata endpoints."""

from fastapi import APIRouter

from ai_portfolio_lab.domain import (
    DEFAULT_ASSETS,
    DEFAULT_PORTFOLIO_INSTRUMENT_IDS,
    INSTRUMENT_BY_ID,
    get_default_asset_infos,
)
from backend.api.schemas.common import AssetInfoResponse, AssetsResponse
from backend.api.serializers import instrument_to_response

router = APIRouter(tags=["assets"])


@router.get("/assets", response_model=AssetsResponse)
def get_assets() -> AssetsResponse:
    """Return selectable default example assets."""
    return AssetsResponse(
        assets=list(DEFAULT_ASSETS),
        asset_details=[
            AssetInfoResponse(
                symbol=asset.symbol,
                friendly_name=asset.friendly_name,
                asset_class=asset.asset_class,
                region=asset.region,
                style=asset.style,
                purpose=asset.purpose,
                description=asset.description,
                risk_label=asset.risk_label,
            )
            for asset in get_default_asset_infos()
        ],
        asset_details_by_instrument=[
            instrument_to_response(INSTRUMENT_BY_ID[instrument_id])
            for instrument_id in DEFAULT_PORTFOLIO_INSTRUMENT_IDS
        ],
    )
