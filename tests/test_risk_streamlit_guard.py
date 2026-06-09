from pathlib import Path


def test_risk_dashboard_does_not_inline_core_risk_formulas() -> None:
    source = Path("app/pages/3_Risk_Dashboard.py").read_text(encoding="utf-8")

    forbidden_tokens = [".cummax(", ".cumprod(", ".rolling(", ".corr("]

    for token in forbidden_tokens:
        assert token not in source
