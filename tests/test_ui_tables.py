import pandas as pd

from ai_portfolio_lab.ui.tables import (
    format_concentration_frame,
    format_drawdown_periods_frame,
    format_exposure_frame,
    format_return_periods_frame,
    format_stress_results_frame,
    format_transactions_frame,
)


def test_format_drawdown_periods_frame_formats_dates_and_percent() -> None:
    frame = pd.DataFrame(
        {
            "start": [pd.Timestamp("2024-01-01")],
            "trough": [pd.Timestamp("2024-01-05")],
            "recovery": [pd.NaT],
            "depth": [-0.1234],
        }
    )

    display = format_drawdown_periods_frame(frame)

    assert display.loc[0, "start"] == "2024-01-01"
    assert display.loc[0, "trough"] == "2024-01-05"
    assert display.loc[0, "recovery"] == ""
    assert display.loc[0, "depth"] == "-12.34%"


def test_format_return_periods_frame_formats_returns() -> None:
    frame = pd.DataFrame({"period": ["2024-01"], "return": [-0.0512]})

    display = format_return_periods_frame(frame)

    assert list(display.columns) == ["period", "return"]
    assert display.loc[0, "return"] == "-5.12%"


def test_format_stress_results_frame_formats_shocks() -> None:
    frame = pd.DataFrame(
        {
            "scenario": ["Equity crash"],
            "portfolio_impact": [-0.2],
            "SPY_shock": [-0.4],
        }
    )

    display = format_stress_results_frame(frame)

    assert display.loc[0, "portfolio_impact"] == "-20.00%"
    assert display.loc[0, "SPY_shock"] == "-40.00%"


def test_format_exposure_and_concentration_frames_format_weights() -> None:
    exposure = format_exposure_frame(
        pd.DataFrame({"group": ["equity"], "weight": [0.6]})
    )
    concentration = format_concentration_frame(
        pd.DataFrame(
            {
                "asset": ["SPY"],
                "weight": [0.6],
                "cumulative_weight": [0.6],
            }
        )
    )

    assert exposure.loc[0, "weight"] == "60.00%"
    assert concentration.loc[0, "weight"] == "60.00%"
    assert concentration.loc[0, "cumulative_weight"] == "60.00%"


def test_format_transactions_frame_formats_numeric_values() -> None:
    frame = pd.DataFrame(
        {
            "asset": ["SPY"],
            "trade_value": [1234.5],
            "cost": [1.23],
            "shares_delta": [12.34567],
            "price": [100.0],
        }
    )

    display = format_transactions_frame(frame)

    assert display.loc[0, "trade_value"] == "$1,234.50"
    assert display.loc[0, "cost"] == "$1.23"
    assert display.loc[0, "shares_delta"] == "12.3457"
    assert display.loc[0, "price"] == "100.0000"
