"""Simple transaction cost model for v0.3 backtests."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TransactionCostModel:
    """Percentage transaction cost charged on absolute trade value."""

    rate: float = 0.0

    def __post_init__(self) -> None:
        if self.rate < 0:
            raise ValueError("Transaction cost rate must be non-negative.")
        if self.rate >= 1:
            raise ValueError("Transaction cost rate must be less than 1.0.")

    def calculate(self, trade_value: float) -> float:
        """Calculate the transaction cost for a signed trade value."""
        return calculate_transaction_cost(trade_value, self.rate)


def calculate_transaction_cost(trade_value: float, rate: float = 0.0) -> float:
    """Return cost as absolute trade value multiplied by the percentage rate."""
    if rate < 0:
        raise ValueError("Transaction cost rate must be non-negative.")
    if rate >= 1:
        raise ValueError("Transaction cost rate must be less than 1.0.")
    return abs(float(trade_value)) * float(rate)
