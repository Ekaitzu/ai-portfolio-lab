from datetime import date

import pytest

from ai_portfolio_lab.backtesting import BacktestConfig
from ai_portfolio_lab.ui.inputs import (
    build_backtest_config,
    normalize_percentage_inputs,
    validate_date_range,
    validate_weight_inputs,
)


def test_validate_weight_inputs_accepts_decimal_weights() -> None:
    weights = validate_weight_inputs({"SPY": 0.6, "QQQ": 0.4})

    assert weights == {"SPY": 0.6, "QQQ": 0.4}


def test_validate_weight_inputs_rejects_weights_that_do_not_sum_to_one() -> None:
    with pytest.raises(ValueError, match="sum to 100%"):
        validate_weight_inputs({"SPY": 0.7, "QQQ": 0.2})


def test_validate_weight_inputs_rejects_negative_weights() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        validate_weight_inputs({"SPY": 1.1, "QQQ": -0.1})


def test_validate_weight_inputs_rejects_empty_weights() -> None:
    with pytest.raises(ValueError, match="Select at least one asset"):
        validate_weight_inputs({})


def test_normalize_percentage_inputs_converts_to_decimals() -> None:
    weights, transaction_cost_rate = normalize_percentage_inputs(
        {"SPY": 60.0, "QQQ": 40.0},
        transaction_cost_percent=0.25,
    )

    assert weights == {"SPY": 0.6, "QQQ": 0.4}
    assert transaction_cost_rate == pytest.approx(0.0025)


def test_build_backtest_config_validates_weights_before_construction() -> None:
    config = build_backtest_config(
        initial_capital=10_000.0,
        weights={"SPY": 0.5, "QQQ": 0.5},
        rebalance_frequency="monthly",
        monthly_contribution=100.0,
        monthly_withdrawal=50.0,
        transaction_cost_rate=0.001,
        benchmark_symbol="SPY",
    )

    assert isinstance(config, BacktestConfig)
    assert config.initial_capital == 10_000.0
    assert config.rebalance_frequency == "monthly"
    assert config.benchmark_symbol == "SPY"


def test_build_backtest_config_rejects_invalid_weight_sum() -> None:
    with pytest.raises(ValueError, match="sum to 100%"):
        build_backtest_config(
            initial_capital=10_000.0,
            weights={"SPY": 0.8, "QQQ": 0.1},
        )


def test_validate_date_range_requires_start_before_end() -> None:
    validate_date_range(date(2020, 1, 1), date(2020, 1, 2))

    with pytest.raises(ValueError, match="Start date"):
        validate_date_range(date(2020, 1, 2), date(2020, 1, 2))
