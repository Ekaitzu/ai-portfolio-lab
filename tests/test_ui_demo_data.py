import pandas as pd
import pytest

from ai_portfolio_lab.ui.demo_data import make_demo_price_frame


def test_make_demo_price_frame_returns_clean_wide_shape() -> None:
    prices = make_demo_price_frame(
        ["SPY", "QQQ"],
        start="2024-01-01",
        end="2024-01-10",
    )

    assert isinstance(prices.index, pd.DatetimeIndex)
    assert prices.index.name == "date"
    assert list(prices.columns) == ["SPY", "QQQ"]
    assert prices.index.is_monotonic_increasing
    assert (prices > 0).all().all()


def test_make_demo_price_frame_is_deterministic() -> None:
    first = make_demo_price_frame(["SPY"], start="2024-01-01", end="2024-01-10")
    second = make_demo_price_frame(["SPY"], start="2024-01-01", end="2024-01-10")

    pd.testing.assert_frame_equal(first, second)


def test_make_demo_price_frame_rejects_empty_symbols() -> None:
    with pytest.raises(ValueError, match="At least one symbol"):
        make_demo_price_frame([], start="2024-01-01", end="2024-01-10")
