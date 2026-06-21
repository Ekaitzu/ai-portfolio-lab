import pytest

from ai_portfolio_lab.risk.exposure import (
    aggregate_exposure,
    calculate_concentration,
)


def test_aggregate_exposure_by_asset_class() -> None:
    exposure = aggregate_exposure({"SPY": 0.50, "QQQ": 0.25, "GLD": 0.25})

    values = dict(zip(exposure["group"], exposure["weight"], strict=True))
    assert values == pytest.approx({"equity": 0.75, "gold": 0.25})


def test_aggregate_exposure_by_region() -> None:
    exposure = aggregate_exposure(
        {"SPY": 0.50, "GLD": 0.25, "BTC-USD": 0.25},
        group_by="region",
    )

    values = dict(zip(exposure["group"], exposure["weight"], strict=True))
    assert values == pytest.approx({"US": 0.50, "global": 0.50})


def test_aggregate_exposure_by_style() -> None:
    exposure = aggregate_exposure(
        {"SPY": 0.60, "QQQ": 0.40},
        group_by="style",
    )

    values = dict(zip(exposure["group"], exposure["weight"], strict=True))
    assert values == pytest.approx({"broad market": 0.60, "technology": 0.40})


def test_exposure_metadata_preserves_existing_global_equity_classification() -> None:
    exposure = aggregate_exposure(
        {"ACWI": 0.40, "URTH": 0.60},
        group_by="style",
    )

    values = dict(zip(exposure["group"], exposure["weight"], strict=True))
    assert values == pytest.approx({"broad market": 1.0})


def test_unknown_assets_group_as_unknown() -> None:
    exposure = aggregate_exposure({"MYSTERY": 1.0})

    assert exposure.loc[0, "group"] == "unknown"
    assert exposure.loc[0, "weight"] == 1.0


def test_calculate_concentration_sorts_and_accumulates_weights() -> None:
    concentration = calculate_concentration({"SPY": 0.25, "QQQ": 0.50, "GLD": 0.25})

    assert concentration["asset"].tolist() == ["QQQ", "SPY", "GLD"]
    assert concentration["weight"].tolist() == pytest.approx([0.50, 0.25, 0.25])
    assert concentration["cumulative_weight"].tolist() == pytest.approx(
        [0.50, 0.75, 1.0]
    )
