import pandas as pd
import pytest

from ai_portfolio_lab.risk.drawdown import (
    calculate_drawdown_series,
    get_max_drawdown_period,
    get_top_drawdown_periods,
)


def _returns(values: list[float]) -> pd.Series:
    return pd.Series(
        values,
        index=pd.date_range("2024-01-01", periods=len(values), freq="D", name="date"),
    )


def test_calculate_drawdown_series_known_example() -> None:
    returns = _returns([0.0, 0.10, -0.20, 0.05])

    drawdown = calculate_drawdown_series(returns)

    expected = pd.Series(
        [0.0, 0.0, -0.20, -0.16],
        index=returns.index,
        name="drawdown",
    )
    pd.testing.assert_series_equal(drawdown, expected)


def test_drawdown_baseline_keeps_first_negative_return_negative() -> None:
    returns = _returns([-0.10, 0.05])

    drawdown = calculate_drawdown_series(returns)

    assert drawdown.iloc[0] == pytest.approx(-0.10)


def test_get_max_drawdown_period_known_recovery() -> None:
    returns = _returns([0.10, -0.20, 0.25])

    period = get_max_drawdown_period(returns)

    assert period.start == pd.Timestamp("2024-01-01")
    assert period.trough == pd.Timestamp("2024-01-02")
    assert period.recovery == pd.Timestamp("2024-01-03")
    assert period.depth == pytest.approx(-0.20)
    assert period.duration_days == 2
    assert period.decline_duration_days == 1
    assert period.decline_duration_observations == 1
    assert period.recovery_duration_days == 1
    assert period.recovery_duration_observations == 1
    assert period.total_underwater_days == 2
    assert period.total_underwater_observations == 2
    assert period.ongoing is False
    assert period.recovered is True


def test_get_top_drawdown_periods_sorts_by_depth() -> None:
    returns = _returns([0.10, -0.10, 0.20, -0.25, 0.40, -0.05])

    periods = get_top_drawdown_periods(returns, top_n=2)

    assert periods["depth"].tolist() == pytest.approx([-0.25, -0.10])
    assert periods["trough"].tolist() == [
        pd.Timestamp("2024-01-04"),
        pd.Timestamp("2024-01-02"),
    ]


def test_unrecovered_drawdown_uses_final_observation_for_underwater_duration() -> None:
    returns = _returns([0.10, -0.20, 0.05, 0.05])

    period = get_max_drawdown_period(returns)

    assert period.recovered is False
    assert period.recovery is None
    assert period.trough == pd.Timestamp("2024-01-02")
    assert period.duration_days == 3
    assert period.decline_duration_days == 1
    assert period.recovery_duration_days is None
    assert period.total_underwater_days == 3
    assert period.total_underwater_observations == 3
    assert period.ongoing is True
