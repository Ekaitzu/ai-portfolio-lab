"""Backtest endpoint."""

from fastapi import APIRouter

from backend.api.errors import KNOWN_DOMAIN_ERRORS, bad_request_from_exception
from backend.api.schemas.backtest import BacktestRequest, BacktestResponse
from backend.api.serializers import serialize_backtest_result
from backend.api.services import prepare_simulation

router = APIRouter(tags=["backtest"])


@router.post("/backtest", response_model=BacktestResponse)
def run_backtest_endpoint(request: BacktestRequest) -> BacktestResponse:
    """Run a historical simulation using existing package backtesting logic."""
    try:
        context = prepare_simulation(request)
    except KNOWN_DOMAIN_ERRORS as exc:
        raise bad_request_from_exception(exc) from exc

    return serialize_backtest_result(
        context.result,
        data_mode=request.data_mode,
        used_demo_data=context.used_demo_data,
        data_source=context.data_source,
        inflation_adjustment=context.inflation_adjustment,
    )
