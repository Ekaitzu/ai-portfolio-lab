"""Fixed inflation and real-output tests."""

import pandas as pd
import pytest

from ai_portfolio_lab.inflation import calculate_fixed_inflation_adjustment


def test_zero_inflation_keeps_nominal_and_real_values_identical() -> None:
    dates = pd.to_datetime(["2024-01-01", "2025-01-01"])
    values = pd.Series([100.0, 110.0], index=dates)
    returns = pd.Series([0.0, 0.10], index=dates)

    result = calculate_fixed_inflation_adjustment(
        portfolio_values=values,
        returns=returns,
        nominal_cagr=0.10,
        inflation_mode="fixed_assumption",
        fixed_annual_inflation_rate=0.0,
    )

    pd.testing.assert_series_equal(
        result.nominal_account_value,
        result.real_account_value.rename("nominal_account_value"),
        check_names=False,
    )
    pd.testing.assert_series_equal(
        result.nominal_performance_wealth_index,
        result.real_performance_wealth_index.rename("nominal_performance_wealth_index"),
        check_names=False,
    )


def test_real_return_uses_exact_compounded_relationship() -> None:
    dates = pd.to_datetime(["2024-01-01", "2025-01-01"])
    values = pd.Series([100.0, 110.0], index=dates)
    returns = pd.Series([0.0, 0.10], index=dates)

    result = calculate_fixed_inflation_adjustment(
        portfolio_values=values,
        returns=returns,
        nominal_cagr=0.10,
        inflation_mode="fixed_assumption",
        fixed_annual_inflation_rate=0.05,
    )

    expected_final = 1.10 / ((1.05) ** (366 / 365.25))
    assert result.real_performance_wealth_index.iloc[-1] == pytest.approx(
        expected_final
    )
    assert result.real_final_account_value == pytest.approx(
        110.0 / result.inflation_index.iloc[-1]
    )


def test_fixed_inflation_requires_valid_rate() -> None:
    values = pd.Series([100.0], index=pd.to_datetime(["2024-01-01"]))
    returns = pd.Series([0.0], index=values.index)

    with pytest.raises(ValueError):
        calculate_fixed_inflation_adjustment(
            portfolio_values=values,
            returns=returns,
            nominal_cagr=0.0,
            inflation_mode="fixed_assumption",
            fixed_annual_inflation_rate=-1.0,
        )
