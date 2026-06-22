"""Risk analysis endpoint."""

from fastapi import APIRouter

from ai_portfolio_lab.domain import PortfolioAllocation
from ai_portfolio_lab.risk import (
    aggregate_exposure,
    calculate_asset_returns,
    calculate_concentration,
    calculate_drawdown_series,
    calculate_rolling_correlation,
    calculate_rolling_volatility,
    get_default_stress_scenarios,
    get_max_drawdown_period,
    get_top_drawdown_periods,
    get_worst_months,
    get_worst_years,
    run_stress_tests,
)
from backend.api.errors import KNOWN_DOMAIN_ERRORS, bad_request_from_exception
from backend.api.schemas.risk import RiskRequest, RiskResponse
from backend.api.serializers import serialize_risk_response
from backend.api.services import prepare_simulation

router = APIRouter(tags=["risk"])


@router.post("/risk", response_model=RiskResponse)
def run_risk_endpoint(request: RiskRequest) -> RiskResponse:
    """Run risk analysis using existing package-level risk helpers."""
    try:
        context = prepare_simulation(request)
        returns = context.result.returns
        target_weights = context.config.target_weights
        weights = (
            dict(target_weights.weights)
            if isinstance(target_weights, PortfolioAllocation)
            else {str(asset): float(weight) for asset, weight in target_weights.items()}
        )
        rolling_correlation = None
        if context.config.benchmark_symbol is not None:
            benchmark_returns = calculate_asset_returns(context.prices)[
                context.config.benchmark_symbol
            ]
            rolling_correlation = calculate_rolling_correlation(
                returns,
                benchmark_returns,
                window=request.rolling_window,
            )
        return serialize_risk_response(
            data_mode=request.data_mode,
            used_demo_data=context.used_demo_data,
            data_source=context.data_source,
            drawdown=calculate_drawdown_series(returns),
            max_drawdown_period=get_max_drawdown_period(returns),
            top_drawdown_periods=get_top_drawdown_periods(
                returns,
                top_n=request.top_n_periods,
            ),
            worst_months=get_worst_months(returns, n=request.top_n_periods),
            worst_years=get_worst_years(returns, n=request.top_n_periods),
            rolling_volatility=calculate_rolling_volatility(
                returns,
                window=request.rolling_window,
            ),
            rolling_correlation=rolling_correlation,
            stress_tests=run_stress_tests(weights, get_default_stress_scenarios()),
            exposure_by_asset_class=aggregate_exposure(
                weights,
                group_by="asset_class",
            ),
            exposure_by_region=aggregate_exposure(weights, group_by="region"),
            exposure_by_style=aggregate_exposure(weights, group_by="style"),
            concentration=calculate_concentration(weights),
        )
    except KNOWN_DOMAIN_ERRORS as exc:
        raise bad_request_from_exception(exc) from exc
