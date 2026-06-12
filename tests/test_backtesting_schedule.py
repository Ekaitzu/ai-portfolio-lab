import pandas as pd
import pytest

from ai_portfolio_lab.backtesting import (
    BacktestConfig,
    run_backtest,
    run_backtest_with_weight_schedule,
)


def _prices() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "SPY": [100.0, 110.0, 120.0],
            "QQQ": [100.0, 90.0, 120.0],
        },
        index=pd.DatetimeIndex(
            ["2024-01-31", "2024-02-29", "2024-03-31"],
            name="date",
        ),
    )


def test_static_schedule_matches_existing_monthly_rebalance_values() -> None:
    prices = _prices()
    config = BacktestConfig(
        initial_capital=1_000.0,
        target_weights={"SPY": 0.5, "QQQ": 0.5},
        rebalance_frequency="monthly",
    )
    schedule = pd.DataFrame(
        {"SPY": [0.5, 0.5, 0.5], "QQQ": [0.5, 0.5, 0.5]},
        index=prices.index,
    )

    regular = run_backtest(prices, config)
    scheduled = run_backtest_with_weight_schedule(prices, config, schedule)

    pd.testing.assert_series_equal(
        scheduled.portfolio_values,
        regular.portfolio_values,
    )
    pd.testing.assert_series_equal(scheduled.returns, regular.returns)


def test_weight_schedule_rejects_bad_dates_and_missing_first_date() -> None:
    prices = _prices()
    config = BacktestConfig(
        initial_capital=1_000.0,
        target_weights={"SPY": 0.5, "QQQ": 0.5},
    )

    bad_date_schedule = pd.DataFrame(
        {"SPY": [0.5], "QQQ": [0.5]},
        index=pd.DatetimeIndex(["2024-02-15"], name="date"),
    )
    missing_first_schedule = pd.DataFrame(
        {"SPY": [0.5], "QQQ": [0.5]},
        index=pd.DatetimeIndex(["2024-02-29"], name="date"),
    )

    with pytest.raises(ValueError, match="dates must exist"):
        run_backtest_with_weight_schedule(prices, config, bad_date_schedule)
    with pytest.raises(ValueError, match="first price date"):
        run_backtest_with_weight_schedule(prices, config, missing_first_schedule)


def test_weight_schedule_rejects_invalid_weights_and_missing_assets() -> None:
    prices = _prices()
    config = BacktestConfig(
        initial_capital=1_000.0,
        target_weights={"SPY": 0.5, "QQQ": 0.5},
    )

    negative = pd.DataFrame(
        {"SPY": [1.1], "QQQ": [-0.1]},
        index=pd.DatetimeIndex(["2024-01-31"], name="date"),
    )
    bad_sum = pd.DataFrame(
        {"SPY": [0.4], "QQQ": [0.4]},
        index=pd.DatetimeIndex(["2024-01-31"], name="date"),
    )
    missing_asset = pd.DataFrame(
        {"SPY": [0.5], "GLD": [0.5]},
        index=pd.DatetimeIndex(["2024-01-31"], name="date"),
    )

    with pytest.raises(ValueError, match="non-negative"):
        run_backtest_with_weight_schedule(prices, config, negative)
    with pytest.raises(ValueError, match="sum to 1.0"):
        run_backtest_with_weight_schedule(prices, config, bad_sum)
    with pytest.raises(ValueError, match="Missing assets"):
        run_backtest_with_weight_schedule(prices, config, missing_asset)


def test_scheduled_backtest_cash_flows_do_not_distort_returns() -> None:
    prices = pd.DataFrame(
        {"SPY": [100.0, 100.0, 100.0]},
        index=pd.date_range("2024-01-31", periods=3, freq="ME", name="date"),
    )
    schedule = pd.DataFrame({"SPY": [1.0]}, index=prices.index[:1])
    config = BacktestConfig(
        initial_capital=1_000.0,
        target_weights={"SPY": 1.0},
        monthly_contribution=100.0,
        monthly_withdrawal=50.0,
    )

    result = run_backtest_with_weight_schedule(prices, config, schedule)

    assert result.portfolio_values.tolist() == [1_000.0, 1_050.0, 1_100.0]
    assert result.returns.tolist() == [0.0, 0.0, 0.0]


def test_scheduled_transaction_costs_reduce_value_and_are_logged() -> None:
    prices = _prices()
    no_cost_config = BacktestConfig(
        initial_capital=1_000.0,
        target_weights={"SPY": 1.0},
    )
    cost_config = BacktestConfig(
        initial_capital=1_000.0,
        target_weights={"SPY": 1.0},
        transaction_cost_rate=0.01,
    )
    schedule = pd.DataFrame(
        {"SPY": [1.0, 0.0], "QQQ": [0.0, 1.0]},
        index=prices.index[:2],
    )

    no_cost = run_backtest_with_weight_schedule(prices, no_cost_config, schedule)
    with_cost = run_backtest_with_weight_schedule(prices, cost_config, schedule)

    assert with_cost.portfolio_values.iloc[-1] < no_cost.portfolio_values.iloc[-1]
    assert with_cost.transactions["cost"].sum() > 0
