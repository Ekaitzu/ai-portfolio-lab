from pathlib import Path

import pandas as pd
import pytest

from ai_portfolio_lab.backtesting.engine import BacktestConfig, run_backtest


def _single_asset_prices(values: list[float]) -> pd.DataFrame:
    return pd.DataFrame(
        {"SPY": values},
        index=pd.date_range("2024-01-31", periods=len(values), freq="ME", name="date"),
    )


def _two_asset_prices() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "SPY": [100.0, 120.0, 130.0, 140.0, 150.0],
            "QQQ": [100.0, 100.0, 90.0, 110.0, 120.0],
        },
        index=pd.DatetimeIndex(
            [
                "2024-01-31",
                "2024-02-01",
                "2024-03-01",
                "2024-04-01",
                "2025-01-02",
            ],
            name="date",
        ),
    )


def test_constant_price_without_cash_flows_gives_zero_returns() -> None:
    prices = _single_asset_prices([100.0, 100.0, 100.0])
    config = BacktestConfig(initial_capital=1_000.0, target_weights={"SPY": 1.0})

    result = run_backtest(prices, config)

    assert result.portfolio_values.tolist() == [1_000.0, 1_000.0, 1_000.0]
    assert result.returns.tolist() == [0.0, 0.0, 0.0]


def test_constant_price_with_monthly_contributions_excludes_cash_flow_returns() -> None:
    prices = _single_asset_prices([100.0, 100.0, 100.0])
    config = BacktestConfig(
        initial_capital=1_000.0,
        target_weights={"SPY": 1.0},
        monthly_contribution=100.0,
    )

    result = run_backtest(prices, config)

    assert result.portfolio_values.tolist() == [1_000.0, 1_100.0, 1_200.0]
    assert result.returns.tolist() == [0.0, 0.0, 0.0]


def test_constant_price_with_monthly_withdrawals_excludes_cash_flow_returns() -> None:
    prices = _single_asset_prices([100.0, 100.0, 100.0])
    config = BacktestConfig(
        initial_capital=1_000.0,
        target_weights={"SPY": 1.0},
        monthly_withdrawal=100.0,
    )

    result = run_backtest(prices, config)

    assert result.portfolio_values.tolist() == [1_000.0, 900.0, 800.0]
    assert result.returns.tolist() == [0.0, 0.0, 0.0]


def test_one_asset_portfolio_tracks_scaled_asset_path_without_costs() -> None:
    prices = pd.DataFrame(
        {"SPY": [100.0, 110.0, 121.0]},
        index=pd.date_range("2024-01-01", periods=3, freq="D", name="date"),
    )
    config = BacktestConfig(initial_capital=1_000.0, target_weights={"SPY": 1.0})

    result = run_backtest(prices, config)

    assert result.portfolio_values.tolist() == [1_000.0, 1_100.0, 1_210.0]
    assert result.returns.tolist() == pytest.approx([0.0, 0.10, 0.10])


def test_backtest_rejects_missing_asset() -> None:
    prices = _single_asset_prices([100.0, 101.0])
    config = BacktestConfig(
        initial_capital=1_000.0,
        target_weights={"SPY": 0.5, "QQQ": 0.5},
    )

    with pytest.raises(ValueError, match="Missing assets"):
        run_backtest(prices, config)


def test_backtest_config_rejects_invalid_initial_capital() -> None:
    with pytest.raises(ValueError, match="positive"):
        BacktestConfig(initial_capital=0.0, target_weights={"SPY": 1.0})


def test_backtest_config_rejects_negative_cash_flows() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        BacktestConfig(
            initial_capital=1_000.0,
            target_weights={"SPY": 1.0},
            monthly_contribution=-1.0,
        )
    with pytest.raises(ValueError, match="non-negative"):
        BacktestConfig(
            initial_capital=1_000.0,
            target_weights={"SPY": 1.0},
            monthly_withdrawal=-1.0,
        )


def test_rebalance_dates_monthly_quarterly_and_yearly() -> None:
    prices = _two_asset_prices()
    monthly = run_backtest(
        prices,
        BacktestConfig(
            initial_capital=1_000.0,
            target_weights={"SPY": 0.5, "QQQ": 0.5},
            rebalance_frequency="monthly",
        ),
    )
    quarterly = run_backtest(
        prices,
        BacktestConfig(
            initial_capital=1_000.0,
            target_weights={"SPY": 0.5, "QQQ": 0.5},
            rebalance_frequency="quarterly",
        ),
    )
    yearly = run_backtest(
        prices,
        BacktestConfig(
            initial_capital=1_000.0,
            target_weights={"SPY": 0.5, "QQQ": 0.5},
            rebalance_frequency="yearly",
        ),
    )

    assert _rebalance_dates(monthly) == [
        pd.Timestamp("2024-02-01"),
        pd.Timestamp("2024-03-01"),
        pd.Timestamp("2024-04-01"),
        pd.Timestamp("2025-01-02"),
    ]
    assert _rebalance_dates(quarterly) == [
        pd.Timestamp("2024-04-01"),
        pd.Timestamp("2025-01-02"),
    ]
    assert _rebalance_dates(yearly) == [pd.Timestamp("2025-01-02")]


def test_zero_cost_rebalance_preserves_current_total_value() -> None:
    prices = _two_asset_prices()
    config = BacktestConfig(
        initial_capital=1_000.0,
        target_weights={"SPY": 0.5, "QQQ": 0.5},
        rebalance_frequency="monthly",
    )

    result = run_backtest(prices, config)

    assert result.portfolio_values.loc["2024-02-01"] == pytest.approx(1_100.0)


def test_transaction_costs_reduce_final_value_versus_no_cost_backtest() -> None:
    prices = _two_asset_prices()
    base_config = BacktestConfig(
        initial_capital=1_000.0,
        target_weights={"SPY": 0.5, "QQQ": 0.5},
        rebalance_frequency="monthly",
    )
    cost_config = BacktestConfig(
        initial_capital=1_000.0,
        target_weights={"SPY": 0.5, "QQQ": 0.5},
        rebalance_frequency="monthly",
        transaction_cost_rate=0.01,
    )

    no_cost = run_backtest(prices, base_config)
    with_cost = run_backtest(prices, cost_config)

    assert with_cost.portfolio_values.iloc[-1] < no_cost.portfolio_values.iloc[-1]
    assert with_cost.transactions["cost"].sum() > 0


def test_benchmark_values_are_returned_when_requested() -> None:
    prices = _two_asset_prices()
    config = BacktestConfig(
        initial_capital=1_000.0,
        target_weights={"SPY": 0.5, "QQQ": 0.5},
        benchmark_symbol="SPY",
    )

    result = run_backtest(prices, config)

    assert result.benchmark_values is not None
    assert result.benchmark_values.iloc[0] == pytest.approx(1_000.0)


def test_backtesting_modules_do_not_import_yfinance() -> None:
    backtesting_dir = Path("src/ai_portfolio_lab/backtesting")

    for path in backtesting_dir.glob("*.py"):
        assert "yfinance" not in path.read_text(encoding="utf-8")


def _rebalance_dates(result) -> list[pd.Timestamp]:
    rebalances = result.transactions[result.transactions["reason"] == "rebalance"]
    return list(rebalances["date"].drop_duplicates())
