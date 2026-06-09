import pandas as pd

from ai_portfolio_lab.data.returns import (
    calculate_daily_returns,
    calculate_monthly_returns,
)


def test_calculate_daily_returns_uses_simple_percentage_returns() -> None:
    prices = pd.DataFrame(
        {
            "SPY": [100.0, 110.0, 121.0],
            "QQQ": [200.0, 220.0, 198.0],
        },
        index=pd.DatetimeIndex(
            ["2024-01-01", "2024-01-02", "2024-01-03"],
            name="date",
        ),
    )

    returns = calculate_daily_returns(prices)

    expected = pd.DataFrame(
        {
            "SPY": [0.10, 0.10],
            "QQQ": [0.10, -0.10],
        },
        index=pd.DatetimeIndex(["2024-01-02", "2024-01-03"], name="date"),
    )
    pd.testing.assert_frame_equal(
        returns,
        expected,
        check_exact=False,
        check_freq=False,
    )


def test_calculate_monthly_returns_uses_month_end_prices() -> None:
    prices = pd.DataFrame(
        {"SPY": [100.0, 110.0, 121.0, 133.1, 146.41]},
        index=pd.DatetimeIndex(
            [
                "2024-01-15",
                "2024-01-31",
                "2024-02-10",
                "2024-02-29",
                "2024-03-31",
            ],
            name="date",
        ),
    )

    returns = calculate_monthly_returns(prices)

    expected = pd.DataFrame(
        {"SPY": [0.21, 0.10]},
        index=pd.DatetimeIndex(["2024-02-29", "2024-03-31"], name="date"),
    )
    pd.testing.assert_frame_equal(
        returns,
        expected,
        check_exact=False,
        check_freq=False,
    )
