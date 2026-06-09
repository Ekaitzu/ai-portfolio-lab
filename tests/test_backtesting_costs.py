import pytest

from ai_portfolio_lab.backtesting.costs import (
    TransactionCostModel,
    calculate_transaction_cost,
)


def test_calculate_transaction_cost_uses_absolute_trade_value() -> None:
    assert calculate_transaction_cost(1_000.0, 0.002) == 2.0
    assert calculate_transaction_cost(-1_000.0, 0.002) == 2.0


def test_transaction_cost_model_rejects_negative_rate() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        TransactionCostModel(-0.01)


def test_transaction_cost_model_rejects_rate_at_or_above_one() -> None:
    with pytest.raises(ValueError, match="less than 1.0"):
        TransactionCostModel(1.0)
