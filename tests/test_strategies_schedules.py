from pathlib import Path

import pandas as pd
import pytest

from ai_portfolio_lab.strategies.schedules import (
    generate_buy_and_hold_weights,
    generate_inverse_volatility_weights,
    generate_momentum_weights,
    generate_periodic_rebalance_weights,
    generate_trend_following_weights,
    generate_volatility_target_weights,
)


def _monthly_prices(data: dict[str, list[float]]) -> pd.DataFrame:
    periods = len(next(iter(data.values())))
    return pd.DataFrame(
        data,
        index=pd.date_range("2024-01-31", periods=periods, freq="ME", name="date"),
    )


def test_buy_and_hold_generates_first_date_only_schedule() -> None:
    prices = _monthly_prices({"SPY": [100.0, 101.0], "QQQ": [100.0, 99.0]})

    schedule = generate_buy_and_hold_weights(prices, {"SPY": 0.6, "QQQ": 0.4})

    assert schedule.index.tolist() == [pd.Timestamp("2024-01-31")]
    assert schedule.loc["2024-01-31"].to_dict() == {"SPY": 0.6, "QQQ": 0.4}


def test_periodic_rebalance_generates_first_date_of_each_period() -> None:
    prices = _monthly_prices({"SPY": [100.0, 101.0, 102.0], "QQQ": [100.0, 99.0, 98.0]})

    schedule = generate_periodic_rebalance_weights(
        prices,
        {"SPY": 0.5, "QQQ": 0.5},
        frequency="monthly",
    )

    assert schedule.index.tolist() == list(prices.index)


def test_dynamic_schedules_fall_back_to_base_weights_without_enough_history() -> None:
    prices = _monthly_prices({"SPY": [100.0, 101.0], "QQQ": [100.0, 99.0]})

    schedule = generate_momentum_weights(
        prices,
        {"SPY": 0.5, "QQQ": 0.5},
        lookback_periods=12,
        top_n=1,
    )

    assert schedule.loc["2024-02-29"].to_dict() == {"SPY": 0.5, "QQQ": 0.5}


def test_momentum_uses_history_before_trade_date() -> None:
    prices = _monthly_prices(
        {
            "SPY": [100.0, 120.0, 50.0],
            "QQQ": [100.0, 100.0, 200.0],
        }
    )

    schedule = generate_momentum_weights(
        prices,
        {"SPY": 0.5, "QQQ": 0.5},
        lookback_periods=1,
        top_n=1,
    )

    assert schedule.loc["2024-03-31", "SPY"] == 1.0
    assert schedule.loc["2024-03-31", "QQQ"] == 0.0


def test_trend_following_uses_prior_close_and_prior_average() -> None:
    prices = _monthly_prices(
        {
            "SPY": [100.0, 120.0, 50.0],
            "QQQ": [100.0, 90.0, 200.0],
            "SHY": [100.0, 100.0, 100.0],
        }
    )

    schedule = generate_trend_following_weights(
        prices,
        {"SPY": 0.5, "QQQ": 0.5},
        trend_window=2,
        cash_like_asset="SHY",
    )

    assert schedule.loc["2024-03-31", "SPY"] == 0.5
    assert schedule.loc["2024-03-31", "QQQ"] == 0.0
    assert schedule.loc["2024-03-31", "SHY"] == 0.5


def test_volatility_targeting_ignores_trade_date_price() -> None:
    first_prices = _monthly_prices(
        {
            "SPY": [100.0, 120.0, 90.0, 500.0],
            "SHY": [100.0, 100.0, 100.0, 100.0],
        }
    )
    second_prices = first_prices.copy()
    second_prices.loc["2024-04-30", "SPY"] = 50.0

    first_schedule = generate_volatility_target_weights(
        first_prices,
        {"SPY": 1.0},
        volatility_window=2,
        target_volatility=0.10,
        cash_like_asset="SHY",
    )
    second_schedule = generate_volatility_target_weights(
        second_prices,
        {"SPY": 1.0},
        volatility_window=2,
        target_volatility=0.10,
        cash_like_asset="SHY",
    )

    pd.testing.assert_series_equal(
        first_schedule.loc["2024-04-30"],
        second_schedule.loc["2024-04-30"],
    )
    assert first_schedule.loc["2024-04-30", "SHY"] > 0.0


def test_inverse_volatility_ignores_trade_date_price() -> None:
    first_prices = _monthly_prices(
        {
            "SPY": [100.0, 120.0, 90.0, 500.0],
            "QQQ": [100.0, 105.0, 104.0, 20.0],
        }
    )
    second_prices = first_prices.copy()
    second_prices.loc["2024-04-30", "SPY"] = 50.0
    second_prices.loc["2024-04-30", "QQQ"] = 500.0

    first_schedule = generate_inverse_volatility_weights(
        first_prices,
        {"SPY": 0.5, "QQQ": 0.5},
        volatility_window=2,
    )
    second_schedule = generate_inverse_volatility_weights(
        second_prices,
        {"SPY": 0.5, "QQQ": 0.5},
        volatility_window=2,
    )

    pd.testing.assert_series_equal(
        first_schedule.loc["2024-04-30"],
        second_schedule.loc["2024-04-30"],
    )


def test_cash_like_asset_is_required_for_defensive_sleeves() -> None:
    prices = _monthly_prices({"SPY": [100.0, 101.0], "QQQ": [100.0, 99.0]})

    with pytest.raises(ValueError, match="cash-like asset"):
        generate_trend_following_weights(
            prices,
            {"SPY": 0.5, "QQQ": 0.5},
            trend_window=2,
        )


def test_strategy_modules_do_not_import_yfinance() -> None:
    strategy_dir = Path("src/ai_portfolio_lab/strategies")

    for path in strategy_dir.glob("*.py"):
        assert "yfinance" not in path.read_text(encoding="utf-8")
