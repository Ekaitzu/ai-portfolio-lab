from pathlib import Path

import pandas as pd
from backend.api.main import app
from fastapi.testclient import TestClient

from ai_portfolio_lab import APP_NAME, APP_VERSION
from ai_portfolio_lab.data import DEFAULT_ASSETS
from ai_portfolio_lab.data.cache import build_cache_key, get_cache_dir
from ai_portfolio_lab.engine_metadata import (
    CURRENCY_POLICY_VERSION,
    FINANCIAL_ENGINE_VERSION,
    FORMULA_SPEC_VERSION,
    INFLATION_POLICY_VERSION,
    PRICE_POLICY_VERSION,
)
from fixtures import make_test_price_frame

client = TestClient(app)


def _payload() -> dict[str, object]:
    return {
        "symbols": ["SPY", "QQQ"],
        "start_date": "2024-01-02",
        "end_date": "2024-03-29",
        "weights": {"SPY": 0.6, "QQQ": 0.4},
        "initial_capital": 10_000.0,
        "rebalance_frequency": "monthly",
        "benchmark_symbol": "SPY",
        "data_mode": "auto",
    }


def _instrument_payload() -> dict[str, object]:
    return {
        "instrument_ids": [
            "etf.ishares.core_sp500.acc",
            "etf.ishares.core_msci_world.acc",
        ],
        "start_date": "2024-01-02",
        "end_date": "2024-03-29",
        "weights": {
            "etf.ishares.core_sp500.acc": 0.6,
            "etf.ishares.core_msci_world.acc": 0.4,
        },
        "initial_capital": 10_000.0,
        "rebalance_frequency": "monthly",
        "benchmark_instrument_id": "etf.vanguard.ftse_all_world.acc",
        "data_mode": "auto",
    }


def _mock_provider(monkeypatch) -> None:
    from backend.api import services

    def fake_download_price_history(
        symbols: list[str],
        start: object,
        end: object,
        interval: str,
    ) -> pd.DataFrame:
        assert interval == "1d"
        return make_test_price_frame(symbols, start=start, end=end)

    monkeypatch.setattr(services, "download_price_history", fake_download_price_history)


def test_health_endpoint_returns_status() -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "name": APP_NAME,
        "version": APP_VERSION,
        "status": "ok",
        "financial_engine_version": FINANCIAL_ENGINE_VERSION,
        "formula_spec_version": FORMULA_SPEC_VERSION,
        "price_policy_version": PRICE_POLICY_VERSION,
        "currency_policy_version": CURRENCY_POLICY_VERSION,
        "inflation_policy_version": INFLATION_POLICY_VERSION,
    }


def test_assets_endpoint_returns_default_assets() -> None:
    response = client.get("/api/assets")

    assert response.status_code == 200
    body = response.json()
    assert body["assets"] == list(DEFAULT_ASSETS)
    assert len(body["asset_details"]) == len(DEFAULT_ASSETS)
    assert body["asset_details"][0]["symbol"] == "SPY"
    assert len(body["asset_details_by_instrument"]) > 0


def test_instruments_endpoint_filters_and_searches_catalog() -> None:
    response = client.get(
        "/api/instruments",
        params={
            "asset_class": "equity",
            "available_for_simulation": "true",
            "q": "SXR8",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert any(
        item["id"] == "etf.ishares.core_sp500.acc" for item in body["instruments"]
    )


def test_instrument_detail_endpoint_returns_one_record() -> None:
    response = client.get("/api/instruments/etf.ishares.core_sp500.acc")

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == "etf.ishares.core_sp500.acc"
    assert body["isin"] == "IE00B5BMR087"
    assert body["historical_series"]["available_for_simulation"] is True


def test_instrument_detail_endpoint_unknown_returns_typed_error() -> None:
    response = client.get("/api/instruments/not.real")

    assert response.status_code == 404
    assert response.json()["detail"]["code"] == "UNKNOWN_INSTRUMENT"


def test_backtest_endpoint_runs_auto_real_data_flow(
    tmp_path,
    monkeypatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    _mock_provider(monkeypatch)

    response = client.post("/api/backtest", json=_payload())

    assert response.status_code == 200
    payload = response.json()
    assert payload["data_mode"] == "auto"
    assert payload["used_demo_data"] is False
    assert payload["data_source"]["actual_source"] == "live"
    assert payload["data_source"]["requested_symbols"] == ["SPY", "QQQ"]
    assert payload["data_source"]["price_series_semantics"] == (
        "portfolio_aligned_adjusted_close"
    )
    assert payload["data_source"]["price_policy_version"] == PRICE_POLICY_VERSION
    assert payload["data_source"]["price_field"] == "Adj Close"
    assert payload["data_source"]["adjustment_basis"] == "provider_adjusted_close"
    assert payload["data_source"]["distributions_adjusted"] is True
    assert payload["data_source"]["splits_adjusted"] is True
    assert (
        payload["data_source"]["financial_engine_version"] == FINANCIAL_ENGINE_VERSION
    )
    assert payload["data_source"]["formula_spec_version"] == FORMULA_SPEC_VERSION
    assert payload["data_source"]["effective_start_date"] == "2024-01-02"
    assert payload["data_source"]["effective_end_date"] == "2024-03-29"
    assert len(payload["portfolio_values"]) > 0
    assert len(payload["returns"]) > 0
    assert payload["portfolio_values"][0]["date"] == "2024-01-02"
    assert set(payload["metrics"]) == {
        "cagr",
        "annualized_volatility",
        "max_drawdown",
        "sharpe_ratio",
        "sortino_ratio",
        "calmar_ratio",
    }
    assert payload["benchmark_values"] is not None


def test_backtest_endpoint_rejects_demo_data_mode() -> None:
    payload = _payload()
    payload["data_mode"] = "demo"

    response = client.post("/api/backtest", json=payload)

    assert response.status_code == 422


def test_backtest_endpoint_rejects_bad_weight_sum() -> None:
    payload = _payload()
    payload["weights"] = {"SPY": 0.6, "QQQ": 0.3}

    response = client.post("/api/backtest", json=payload)

    assert response.status_code == 422


def test_backtest_endpoint_rejects_missing_weight_asset() -> None:
    payload = _payload()
    payload["weights"] = {"SPY": 1.0}

    response = client.post("/api/backtest", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"]["code"] == "INVALID_INSTRUMENT_WEIGHTS"


def test_backtest_endpoint_rejects_bad_capital() -> None:
    payload = _payload()
    payload["initial_capital"] = -1.0

    response = client.post("/api/backtest", json=payload)

    assert response.status_code == 422


def test_backtest_endpoint_rejects_invalid_dates() -> None:
    payload = _payload()
    payload["start_date"] = "2024-03-31"
    payload["end_date"] = "2024-01-01"

    response = client.post("/api/backtest", json=payload)

    assert response.status_code == 422


def test_backtest_endpoint_cache_miss_returns_typed_404(
    tmp_path,
    monkeypatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    payload = _payload()
    payload["data_mode"] = "cache_only"

    response = client.post("/api/backtest", json=payload)

    assert response.status_code == 404
    assert response.json()["detail"] == {
        "code": "CACHE_MISS",
        "message": (
            "No saved market data is available for the requested symbols and date "
            "range. Use automatic or live market data to populate the cache."
        ),
        "retryable": False,
    }


def test_backtest_endpoint_corrupt_cache_returns_typed_409(
    tmp_path,
    monkeypatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    payload = _payload()
    payload["data_mode"] = "cache_only"
    key = build_cache_key(
        ["SPY", "QQQ"],
        payload["start_date"],
        payload["end_date"],
        provider="yfinance",
    )
    processed_path = get_cache_dir("processed", tmp_path) / key
    processed_path.parent.mkdir(parents=True)
    processed_path.write_text("not,a,price,frame\n", encoding="utf-8")

    response = client.post("/api/backtest", json=payload)

    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "CACHE_CORRUPT"


def test_backtest_endpoint_provider_failure_returns_typed_503(
    tmp_path,
    monkeypatch,
) -> None:
    from backend.api import services

    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))

    def failing_download(*_args: object, **_kwargs: object) -> pd.DataFrame:
        raise RuntimeError("network unavailable")

    monkeypatch.setattr(services, "download_price_history", failing_download)

    response = client.post("/api/backtest", json=_payload())

    assert response.status_code == 503
    assert response.json()["detail"]["code"] == "PROVIDER_TEMPORARY_FAILURE"


def test_backtest_endpoint_unusable_provider_data_returns_typed_502(
    tmp_path,
    monkeypatch,
) -> None:
    from backend.api import services

    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))

    def incomplete_download(
        symbols: list[str],
        start: object,
        end: object,
        interval: str,
    ) -> pd.DataFrame:
        return make_test_price_frame(["SPY"], start=start, end=end)

    monkeypatch.setattr(services, "download_price_history", incomplete_download)

    response = client.post("/api/backtest", json=_payload())

    assert response.status_code == 502
    assert response.json()["detail"]["code"] == "PROVIDER_DATA_UNUSABLE"


def test_backtest_endpoint_coverage_error_returns_typed_422(
    tmp_path,
    monkeypatch,
) -> None:
    from backend.api import services

    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))

    def incomplete_coverage(
        symbols: list[str],
        start: object,
        end: object,
        interval: str,
    ) -> pd.DataFrame:
        _ = start, interval
        return make_test_price_frame(symbols, start="2024-01-10", end=end)

    monkeypatch.setattr(services, "download_price_history", incomplete_coverage)

    response = client.post("/api/backtest", json=_payload())

    assert response.status_code == 422
    assert response.json()["detail"]["code"] == "START_COVERAGE_UNAVAILABLE"


def test_readiness_endpoint_check_only_reports_fetch_required(
    tmp_path,
    monkeypatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    payload = _payload()
    payload["fetch_policy"] = "check_only"

    response = client.post("/api/data/readiness", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["ready"] is False
    assert body["status"] == "fetch_required"
    assert {record["readiness_status"] for record in body["records"]} == {
        "fetch_required"
    }


def test_readiness_endpoint_fetch_if_needed_reports_ready(
    tmp_path,
    monkeypatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    _mock_provider(monkeypatch)
    payload = _payload()
    payload["fetch_policy"] = "fetch_if_needed"

    response = client.post("/api/data/readiness", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["ready"] is True
    assert body["effective_start_date"] == "2024-01-02"
    assert body["effective_end_date"] == "2024-03-29"
    assert {record["readiness_status"] for record in body["records"]} == {
        "ready_fetched"
    }


def test_readiness_endpoint_cache_only_reports_cache_miss(
    tmp_path,
    monkeypatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    payload = _payload()
    payload["data_mode"] = "cache_only"
    payload["fetch_policy"] = "check_only"

    response = client.post("/api/data/readiness", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["ready"] is False
    assert body["status"] == "cache_only_miss"


def test_risk_endpoint_runs_auto_real_data_flow(
    tmp_path,
    monkeypatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    _mock_provider(monkeypatch)
    payload = _payload()
    payload["rolling_window"] = 5
    payload["top_n_periods"] = 3

    response = client.post("/api/risk", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["data_mode"] == "auto"
    assert body["used_demo_data"] is False
    assert body["data_source"]["actual_source"] == "live"
    assert len(body["drawdown"]) > 0
    assert len(body["worst_months"]) <= 3
    assert len(body["rolling_volatility"]) > 0
    assert body["rolling_correlation"] is not None


def test_risk_endpoint_rejects_invalid_rolling_window() -> None:
    payload = _payload()
    payload["rolling_window"] = 1

    response = client.post("/api/risk", json=payload)

    assert response.status_code == 422


def test_risk_endpoint_rejects_unknown_benchmark_symbol() -> None:
    payload = _payload()
    payload["benchmark_symbol"] = "NOT-A-SYMBOL"

    response = client.post("/api/risk", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"]["code"] == "INVALID_AUXILIARY_INSTRUMENT"


def test_backtest_endpoint_rejects_mixed_identifier_modes() -> None:
    payload = _instrument_payload()
    payload["symbols"] = ["SPY"]

    response = client.post("/api/backtest", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"]["code"] == "MIXED_IDENTIFIER_MODES"


def test_backtest_endpoint_rejects_missing_identifier_mode() -> None:
    payload = _payload()
    payload.pop("symbols")

    response = client.post("/api/backtest", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"]["code"] == "MIXED_IDENTIFIER_MODES"


def test_backtest_endpoint_rejects_wrong_instrument_weight_keys() -> None:
    payload = _instrument_payload()
    payload["weights"] = {"SPY": 1.0}

    response = client.post("/api/backtest", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"]["code"] == "INVALID_INSTRUMENT_WEIGHTS"


def test_backtest_endpoint_runs_instrument_auto_flow_with_stable_ids(
    tmp_path,
    monkeypatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    _mock_provider(monkeypatch)

    response = client.post("/api/backtest", json=_instrument_payload())

    assert response.status_code == 200
    body = response.json()
    assert body["used_demo_data"] is False
    assert body["data_source"]["actual_source"] == "live"
    assert body["data_source"]["requested_instrument_ids"] == [
        "etf.ishares.core_sp500.acc",
        "etf.ishares.core_msci_world.acc",
    ]
    assert body["data_source"]["instrument_mappings"][0]["instrument_id"].startswith(
        "etf."
    )
    assert set(body["weights"][0]["weights"]) == {
        "etf.ishares.core_sp500.acc",
        "etf.ishares.core_msci_world.acc",
    }


def test_backtest_endpoint_rejects_reference_only_instrument_simulation() -> None:
    payload = {
        **_instrument_payload(),
        "instrument_ids": ["fund.fidelity.sp500.p_acc_eur"],
        "weights": {"fund.fidelity.sp500.p_acc_eur": 1.0},
        "benchmark_instrument_id": None,
    }

    response = client.post("/api/backtest", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"]["code"] == "INSTRUMENT_HISTORY_UNAVAILABLE"


def test_risk_endpoint_resolves_instrument_benchmark(
    tmp_path,
    monkeypatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    _mock_provider(monkeypatch)
    payload = _instrument_payload()
    payload["rolling_window"] = 5
    payload["top_n_periods"] = 3

    response = client.post("/api/risk", json=payload)

    assert response.status_code == 200
    assert response.json()["rolling_correlation"] is not None


def test_strategy_endpoint_resolves_defensive_instrument(
    tmp_path,
    monkeypatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    _mock_provider(monkeypatch)
    payload = {
        **_instrument_payload(),
        "instrument_ids": [
            "etf.ishares.core_sp500.acc",
            "etf.ishares.euro_govt_1_3yr.dist",
        ],
        "weights": {
            "etf.ishares.core_sp500.acc": 0.6,
            "etf.ishares.euro_govt_1_3yr.dist": 0.4,
        },
        "strategies": [
            {
                "strategy_type": "trend-following",
                "trend_window": 5,
                "defensive_instrument_id": "etf.ishares.euro_govt_1_3yr.dist",
            }
        ],
    }

    response = client.post("/api/strategies/compare", json=payload)

    assert response.status_code == 200
    assert len(response.json()["runs"]) == 1


def test_strategy_compare_endpoint_runs_auto_real_data_flow(
    tmp_path,
    monkeypatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    _mock_provider(monkeypatch)
    payload = _payload()
    payload["strategies"] = [
        {"strategy_type": "buy-and-hold"},
        {"strategy_type": "periodic-rebalance", "rebalance_frequency": "monthly"},
        {
            "strategy_type": "momentum-12m",
            "lookback_periods": 5,
            "top_n": 1,
        },
    ]

    response = client.post("/api/strategies/compare", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["data_mode"] == "auto"
    assert body["used_demo_data"] is False
    assert body["data_source"]["actual_source"] == "live"
    assert len(body["comparison"]) == 3
    assert len(body["runs"]) == 3
    assert body["runs"][0]["name"] == "Buy & Hold"


def test_strategy_compare_endpoint_rejects_empty_strategy_list() -> None:
    payload = _payload()
    payload["strategies"] = []

    response = client.post("/api/strategies/compare", json=payload)

    assert response.status_code == 422


def test_strategy_compare_endpoint_rejects_missing_cash_like_asset(
    tmp_path,
    monkeypatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    _mock_provider(monkeypatch)
    payload = _payload()
    payload["strategies"] = [
        {
            "strategy_type": "trend-following",
            "trend_window": 5,
            "cash_like_asset": "SHY",
        }
    ]

    response = client.post("/api/strategies/compare", json=payload)

    assert response.status_code == 400
    assert "Cash-like asset" in response.json()["detail"]


def test_backend_does_not_import_streamlit() -> None:
    backend_files = Path("backend").rglob("*.py")
    for path in backend_files:
        assert "streamlit" not in path.read_text(encoding="utf-8")
