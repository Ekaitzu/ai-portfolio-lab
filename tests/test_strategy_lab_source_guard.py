from pathlib import Path


def test_strategy_lab_page_does_not_inline_strategy_formulas() -> None:
    source = Path("app/pages/4_Strategy_Lab.py").read_text(encoding="utf-8")

    forbidden_tokens = [".pct_change(", ".rolling(", ".cumprod(", ".corr("]

    for token in forbidden_tokens:
        assert token not in source
