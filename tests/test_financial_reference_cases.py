import sys
from types import SimpleNamespace

import pandas as pd
import pytest

from ai_portfolio_lab.backtesting import BacktestConfig, run_backtest
from ai_portfolio_lab.backtesting.metrics import calculate_portfolio_metrics
from ai_portfolio_lab.data.loaders import download_price_history
from ai_portfolio_lab.data.returns import calculate_daily_returns
from ai_portfolio_lab.risk.drawdown import (
    calculate_drawdown_series,
    get_max_drawdown_period,
)


def test_case_a_single_asset_no_flows_reference() -> None:
    dates = pd.date_range("2024-01-01", periods=3, freq="D", name="date")
    prices = pd.DataFrame({"A": [100.0, 110.0, 121.0]}, index=dates)

    asset_returns = calculate_daily_returns(prices)
    result = run_backtest(
        prices,
        BacktestConfig(initial_capital=1_000.0, target_weights={"A": 1.0}),
    )

    assert asset_returns["A"].tolist() == pytest.approx([0.10, 0.10])
    assert result.returns.tolist() == pytest.approx([0.0, 0.10, 0.10])
    assert ((1.0 + result.returns).cumprod()).tolist() == pytest.approx(
        [1.0, 1.10, 1.21]
    )
    assert result.portfolio_values.iloc[-1] == pytest.approx(1_210.0)
    assert result.metrics.max_drawdown == 0.0
    expected_cagr = 1.21 ** (1.0 / (2 / 365.25)) - 1.0
    assert result.metrics.cagr == pytest.approx(expected_cagr)


def test_case_b_recovered_drawdown_reference() -> None:
    returns = pd.Series(
        [0.0, 0.20, -0.25, 1.0 / 9.0, 0.20],
        index=pd.date_range("2024-01-01", periods=5, freq="D", name="date"),
    )

    drawdown = calculate_drawdown_series(returns)
    period = get_max_drawdown_period(returns)

    assert drawdown.min() == pytest.approx(-0.25)
    assert period.start == pd.Timestamp("2024-01-02")
    assert period.trough == pd.Timestamp("2024-01-03")
    assert period.recovery == pd.Timestamp("2024-01-05")
    assert period.depth == pytest.approx(-0.25)
    assert period.decline_duration_days == 1
    assert period.recovery_duration_days == 2
    assert period.total_underwater_days == 3
    assert period.ongoing is False


def test_case_c_unrecovered_drawdown_reference() -> None:
    returns = pd.Series(
        [0.0, 0.20, -0.25, 105.0 / 90.0 - 1.0],
        index=pd.date_range("2024-01-01", periods=4, freq="D", name="date"),
    )

    period = get_max_drawdown_period(returns)

    assert period.recovery is None
    assert period.ongoing is True
    assert period.total_underwater_days == 2
    assert period.recovery_duration_days is None


def test_case_d_contribution_does_not_create_investment_return() -> None:
    dates = pd.DatetimeIndex(["2024-01-31", "2024-02-01"], name="date")
    prices = pd.DataFrame({"A": [100.0, 100.0]}, index=dates)

    result = run_backtest(
        prices,
        BacktestConfig(
            initial_capital=1_000.0,
            target_weights={"A": 1.0},
            monthly_contribution=100.0,
        ),
    )

    assert result.portfolio_values.tolist() == pytest.approx([1_000.0, 1_100.0])
    assert result.returns.tolist() == pytest.approx([0.0, 0.0])
    assert calculate_drawdown_series(result.returns).tolist() == pytest.approx(
        [0.0, 0.0]
    )


def test_case_e_withdrawal_does_not_create_investment_loss() -> None:
    dates = pd.DatetimeIndex(["2024-01-31", "2024-02-01"], name="date")
    prices = pd.DataFrame({"A": [100.0, 100.0]}, index=dates)

    result = run_backtest(
        prices,
        BacktestConfig(
            initial_capital=1_000.0,
            target_weights={"A": 1.0},
            monthly_withdrawal=100.0,
        ),
    )

    assert result.portfolio_values.tolist() == pytest.approx([1_000.0, 900.0])
    assert result.returns.tolist() == pytest.approx([0.0, 0.0])


def test_case_f_two_assets_monthly_rebalance_reference() -> None:
    dates = pd.DatetimeIndex(["2024-01-31", "2024-02-01"], name="date")
    prices = pd.DataFrame(
        {"A": [100.0, 200.0], "B": [100.0, 100.0]},
        index=dates,
    )

    result = run_backtest(
        prices,
        BacktestConfig(
            initial_capital=1_000.0,
            target_weights={"A": 0.5, "B": 0.5},
            rebalance_frequency="monthly",
        ),
    )

    assert result.portfolio_values.tolist() == pytest.approx([1_000.0, 1_500.0])
    assert result.returns.tolist() == pytest.approx([0.0, 0.5])
    final_weights = result.weights.iloc[-1].to_dict()
    assert final_weights == pytest.approx({"A": 0.5, "B": 0.5})
    trades = result.transactions[result.transactions["reason"] == "rebalance"]
    assert trades.set_index("asset")["trade_value"].to_dict() == pytest.approx(
        {"A": -250.0, "B": 250.0}
    )


def test_case_g_provider_adjusted_distribution_policy(monkeypatch) -> None:
    dates = pd.DatetimeIndex(["2024-01-01", "2024-01-02"], name="date")

    def download(**_kwargs: object) -> pd.DataFrame:
        return pd.DataFrame(
            {"Close": [100.0, 90.0], "Adj Close": [100.0, 100.0]},
            index=dates,
        )

    monkeypatch.setitem(sys.modules, "yfinance", SimpleNamespace(download=download))

    prices = download_price_history("DIST", "2024-01-01", "2024-01-03")
    returns = calculate_daily_returns(prices)

    assert prices["DIST"].tolist() == pytest.approx([100.0, 100.0])
    assert returns["DIST"].tolist() == pytest.approx([0.0])


def test_case_h_provider_adjusted_split_policy(monkeypatch) -> None:
    dates = pd.DatetimeIndex(["2024-01-01", "2024-01-02"], name="date")

    def download(**_kwargs: object) -> pd.DataFrame:
        return pd.DataFrame(
            {"Close": [100.0, 50.0], "Adj Close": [50.0, 50.0]},
            index=dates,
        )

    monkeypatch.setitem(sys.modules, "yfinance", SimpleNamespace(download=download))

    prices = download_price_history("SPLIT", "2024-01-01", "2024-01-03")
    returns = calculate_daily_returns(prices)

    assert prices["SPLIT"].tolist() == pytest.approx([50.0, 50.0])
    assert returns["SPLIT"].tolist() == pytest.approx([0.0])


def test_reference_metrics_use_initial_baseline_for_drawdown() -> None:
    returns = pd.Series(
        [-0.10, 0.0],
        index=pd.date_range("2024-01-01", periods=2, freq="D", name="date"),
    )

    metrics = calculate_portfolio_metrics(returns)

    assert metrics.max_drawdown == pytest.approx(-0.10)
