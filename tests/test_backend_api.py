from pathlib import Path

import pandas as pd
from backend.api.main import app
from fastapi.testclient import TestClient

from ai_portfolio_lab import APP_NAME, APP_VERSION
from ai_portfolio_lab.data import DEFAULT_ASSETS, make_demo_price_frame

client = TestClient(app)


def _payload() -> dict[str, object]:
    return {
        "symbols": ["SPY", "QQQ"],
        "start_date": "2024-01-01",
        "end_date": "2024-03-31",
        "weights": {"SPY": 0.6, "QQQ": 0.4},
        "initial_capital": 10_000.0,
        "rebalance_frequency": "monthly",
        "benchmark_symbol": "SPY",
        "data_mode": "demo",
    }


def test_health_endpoint_returns_status() -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "name": APP_NAME,
        "version": APP_VERSION,
        "status": "ok",
    }


def test_assets_endpoint_returns_default_assets() -> None:
    response = client.get("/api/assets")

    assert response.status_code == 200
    assert response.json()["assets"] == list(DEFAULT_ASSETS)


def test_backtest_endpoint_runs_offline_demo_flow() -> None:
    response = client.post("/api/backtest", json=_payload())

    assert response.status_code == 200
    payload = response.json()
    assert payload["data_mode"] == "demo"
    assert payload["used_demo_data"] is True
    assert len(payload["portfolio_values"]) > 0
    assert len(payload["returns"]) > 0
    assert payload["portfolio_values"][0]["date"] == "2024-01-01"
    assert set(payload["metrics"]) == {
        "cagr",
        "annualized_volatility",
        "max_drawdown",
        "sharpe_ratio",
        "sortino_ratio",
        "calmar_ratio",
    }
    assert payload["annual_returns"][0]["year"] == 2024
    assert payload["benchmark_values"] is not None


def test_backtest_endpoint_rejects_bad_weight_sum() -> None:
    payload = _payload()
    payload["weights"] = {"SPY": 0.6, "QQQ": 0.3}

    response = client.post("/api/backtest", json=payload)

    assert response.status_code == 422


def test_backtest_endpoint_rejects_missing_weight_asset() -> None:
    payload = _payload()
    payload["weights"] = {"SPY": 1.0}

    response = client.post("/api/backtest", json=payload)

    assert response.status_code == 422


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


def test_backtest_endpoint_live_mode_can_be_mocked(monkeypatch) -> None:
    from backend.api import services

    def fake_load_price_history(
        symbols: list[str],
        start: object,
        end: object,
        *,
        use_cache: bool,
    ) -> pd.DataFrame:
        assert use_cache is True
        return make_demo_price_frame(symbols, start=start, end=end)

    monkeypatch.setattr(services, "load_price_history", fake_load_price_history)
    payload = _payload()
    payload["data_mode"] = "live"

    response = client.post("/api/backtest", json=payload)

    assert response.status_code == 200
    assert response.json()["data_mode"] == "live"
    assert response.json()["used_demo_data"] is False


def test_risk_endpoint_runs_offline_demo_flow() -> None:
    payload = _payload()
    payload["rolling_window"] = 5
    payload["top_n_periods"] = 3

    response = client.post("/api/risk", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["data_mode"] == "demo"
    assert body["used_demo_data"] is True
    assert len(body["drawdown"]) > 0
    assert set(body["max_drawdown_period"]) == {
        "start",
        "trough",
        "recovery",
        "depth",
        "duration_days",
        "recovered",
    }
    assert len(body["worst_months"]) <= 3
    assert len(body["worst_years"]) <= 3
    assert len(body["rolling_volatility"]) > 0
    assert body["rolling_correlation"] is not None
    assert len(body["stress_tests"]) > 0
    assert len(body["exposure_by_asset_class"]) > 0
    assert len(body["exposure_by_region"]) > 0
    assert len(body["exposure_by_style"]) > 0
    assert len(body["concentration"]) == 2


def test_risk_endpoint_rejects_invalid_rolling_window() -> None:
    payload = _payload()
    payload["rolling_window"] = 1

    response = client.post("/api/risk", json=payload)

    assert response.status_code == 422


def test_risk_endpoint_rejects_missing_benchmark_symbol() -> None:
    payload = _payload()
    payload["benchmark_symbol"] = "GLD"

    response = client.post("/api/risk", json=payload)

    assert response.status_code == 422


def test_strategy_compare_endpoint_runs_offline_demo_flow() -> None:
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
    assert body["data_mode"] == "demo"
    assert body["used_demo_data"] is True
    assert len(body["comparison"]) == 3
    assert len(body["runs"]) == 3
    assert body["runs"][0]["name"] == "Buy & Hold"
    assert len(body["runs"][0]["portfolio_values"]) > 0
    assert len(body["runs"][0]["drawdown"]) > 0
    assert set(body["runs"][0]["metrics"]) == {
        "cagr",
        "annualized_volatility",
        "max_drawdown",
        "sharpe_ratio",
        "sortino_ratio",
        "calmar_ratio",
    }


def test_strategy_compare_endpoint_rejects_empty_strategy_list() -> None:
    payload = _payload()
    payload["strategies"] = []

    response = client.post("/api/strategies/compare", json=payload)

    assert response.status_code == 422


def test_strategy_compare_endpoint_rejects_missing_cash_like_asset() -> None:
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
