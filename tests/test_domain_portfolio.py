import pandas as pd
import pytest

from ai_portfolio_lab.domain.portfolio import PortfolioAllocation


def test_portfolio_allocation_accepts_valid_weights() -> None:
    allocation = PortfolioAllocation({"SPY": 0.6, "QQQ": 0.4})

    assert allocation.assets == ("SPY", "QQQ")
    pd.testing.assert_series_equal(
        allocation.as_series(),
        pd.Series({"SPY": 0.6, "QQQ": 0.4}, dtype=float),
    )


def test_portfolio_allocation_rejects_empty_weights() -> None:
    with pytest.raises(ValueError, match="at least one asset"):
        PortfolioAllocation({})


def test_portfolio_allocation_rejects_negative_weights() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        PortfolioAllocation({"SPY": 1.1, "QQQ": -0.1})


def test_portfolio_allocation_rejects_weights_that_do_not_sum_to_one() -> None:
    with pytest.raises(ValueError, match="sum to 1.0"):
        PortfolioAllocation({"SPY": 0.5, "QQQ": 0.4})


def test_portfolio_allocation_validates_requested_assets_exist() -> None:
    allocation = PortfolioAllocation({"SPY": 0.5, "QQQ": 0.5})

    with pytest.raises(ValueError, match="missing"):
        allocation.validate_assets_exist(["SPY"])
