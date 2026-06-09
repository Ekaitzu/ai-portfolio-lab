import pytest

from ai_portfolio_lab.risk.stress import StressScenario, run_stress_tests


def test_stress_tests_apply_weighted_portfolio_impact() -> None:
    scenario = StressScenario(
        name="Simple shock",
        description="Two-asset deterministic test.",
        shocks={"SPY": -0.20, "GLD": 0.10},
    )

    results = run_stress_tests({"SPY": 0.75, "GLD": 0.25}, [scenario])

    assert results.loc[0, "portfolio_impact"] == pytest.approx(-0.125)


def test_stress_tests_use_ticker_specific_shock_before_class() -> None:
    scenario = StressScenario(
        name="Ticker priority",
        description="Ticker-specific shock should win.",
        shocks={"BTC-USD": -0.70, "crypto": -0.20},
    )

    results = run_stress_tests({"BTC-USD": 1.0}, [scenario])

    assert results.loc[0, "portfolio_impact"] == pytest.approx(-0.70)


def test_stress_tests_use_asset_class_fallback() -> None:
    scenario = StressScenario(
        name="Class fallback",
        description="Asset class shock should apply.",
        shocks={"equity": -0.30},
    )

    results = run_stress_tests({"SPY": 1.0}, [scenario])

    assert results.loc[0, "portfolio_impact"] == pytest.approx(-0.30)


def test_stress_tests_use_style_fallback_after_class() -> None:
    scenario = StressScenario(
        name="Style fallback",
        description="Style shock should apply when class is not supplied.",
        shocks={"technology": -0.50},
    )

    results = run_stress_tests({"QQQ": 1.0}, [scenario])

    assert results.loc[0, "portfolio_impact"] == pytest.approx(-0.50)


def test_stress_tests_unknown_assets_default_to_zero_shock() -> None:
    scenario = StressScenario(
        name="Unknown fallback",
        description="Unknown asset should not receive unrelated shocks.",
        shocks={"equity": -0.30},
    )

    results = run_stress_tests({"MYSTERY": 1.0}, [scenario])

    assert results.loc[0, "portfolio_impact"] == 0.0
