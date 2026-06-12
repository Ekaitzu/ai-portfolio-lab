import pandas as pd

from ai_portfolio_lab.ui.components import (
    format_card_value,
    settings_summary_frame,
    tone_for_signed_value,
    weight_summary_card,
)


def test_format_card_value_handles_common_metric_styles() -> None:
    assert format_card_value(0.1234, style="percent") == "12.34%"
    assert format_card_value(1.2345, style="ratio") == "1.23"
    assert format_card_value(1234.5, style="currency") == "$1,234.50"
    assert format_card_value(42.4, style="integer") == "42"


def test_format_card_value_handles_signed_values() -> None:
    assert format_card_value(0.1234, style="percent", signed=True) == "+12.34%"
    assert format_card_value(1234.5, style="currency", signed=True) == "+$1,234.50"
    assert format_card_value(-1234.5, style="currency", signed=True) == "-$1,234.50"


def test_tone_for_signed_value_respects_positive_direction() -> None:
    assert tone_for_signed_value(0.0) == "neutral"
    assert tone_for_signed_value(0.01) == "success"
    assert tone_for_signed_value(-0.01) == "error"
    assert tone_for_signed_value(-0.01, positive_is_good=False) == "success"


def test_weight_summary_card_reports_validation_tone() -> None:
    valid = weight_summary_card({"SPY": 60.0, "QQQ": 40.0})
    invalid = weight_summary_card({"SPY": 60.0, "QQQ": 30.0})

    assert valid.value == "100.00%"
    assert valid.tone == "success"
    assert invalid.value == "90.00%"
    assert invalid.tone == "warning"


def test_settings_summary_frame_preserves_expected_rows() -> None:
    frame = settings_summary_frame(
        symbols=("SPY", "QQQ"),
        start_date="2020-01-01",
        end_date="2020-12-31",
        weights={"SPY": 0.6, "QQQ": 0.4},
    )

    expected = pd.DataFrame(
        {
            "Setting": ["Assets", "Date range", "Target weights"],
            "Value": [
                "SPY, QQQ",
                "2020-01-01 to 2020-12-31",
                "SPY: 60.00%, QQQ: 40.00%",
            ],
        }
    )
    pd.testing.assert_frame_equal(frame, expected)
