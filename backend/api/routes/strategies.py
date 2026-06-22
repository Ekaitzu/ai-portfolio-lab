"""Strategy comparison endpoint."""

from fastapi import APIRouter

from ai_portfolio_lab.strategies import StrategyParameters, run_strategy_comparison
from backend.api.errors import KNOWN_DOMAIN_ERRORS, bad_request_from_exception
from backend.api.schemas.strategies import (
    StrategyComparisonRequest,
    StrategyComparisonResponse,
)
from backend.api.serializers import serialize_strategy_comparison
from backend.api.services import (
    build_backtest_config,
    load_price_data_for_request,
    resolve_defensive_asset,
)

router = APIRouter(tags=["strategies"])


@router.post("/strategies/compare", response_model=StrategyComparisonResponse)
def compare_strategies_endpoint(
    request: StrategyComparisonRequest,
) -> StrategyComparisonResponse:
    """Compare educational strategies using existing strategy helpers."""
    try:
        price_context = load_price_data_for_request(request)
        config = build_backtest_config(request)
        strategies = [
            StrategyParameters(
                strategy_type=parameters.strategy_type,
                rebalance_frequency=parameters.rebalance_frequency,
                lookback_periods=parameters.lookback_periods,
                top_n=parameters.top_n,
                trend_window=parameters.trend_window,
                volatility_window=parameters.volatility_window,
                target_volatility=parameters.target_volatility,
                cash_like_asset=resolve_defensive_asset(
                    request,
                    cash_like_asset=parameters.cash_like_asset,
                    defensive_instrument_id=parameters.defensive_instrument_id,
                ),
            )
            for parameters in request.strategies
        ]
        comparison = run_strategy_comparison(price_context.prices, config, strategies)
    except KNOWN_DOMAIN_ERRORS as exc:
        raise bad_request_from_exception(exc) from exc

    return serialize_strategy_comparison(
        comparison,
        data_mode=request.data_mode,
        used_demo_data=False,
        data_source=price_context.data_source,
    )
