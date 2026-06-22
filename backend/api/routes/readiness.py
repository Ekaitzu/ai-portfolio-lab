"""Market-data readiness endpoint."""

from fastapi import APIRouter

from backend.api.errors import KNOWN_DOMAIN_ERRORS, bad_request_from_exception
from backend.api.schemas.readiness import (
    DataReadinessRequest,
    DataReadinessResponse,
)
from backend.api.serializers import readiness_to_response
from backend.api.services import check_data_readiness

router = APIRouter(tags=["data"])


@router.post("/data/readiness", response_model=DataReadinessResponse)
def data_readiness_endpoint(
    request: DataReadinessRequest,
) -> DataReadinessResponse:
    """Check real historical-data readiness without running analytics."""
    try:
        return readiness_to_response(check_data_readiness(request))
    except KNOWN_DOMAIN_ERRORS as exc:
        raise bad_request_from_exception(exc) from exc
