from backend.api.main import app
from fastapi.testclient import TestClient

client = TestClient(app)


def _payload(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "goal": "long_term_wealth",
        "time_horizon": "10_to_20",
        "liquidity_timing": "over_5",
        "emergency_reserve": "adequate",
        "income_stability": "stable",
        "known_expense": "not_expected",
        "loss_capacity": "uncomfortable",
        "loss_reaction": "wait",
        "experience": "basic_index_funds",
        "contribution_pattern": "monthly",
        "product_preference": "either",
        "broad_diversified_only": True,
        "exclude_thematic_sector": True,
        "crypto_preference": "no_crypto",
    }
    payload.update(overrides)
    return payload


def test_builder_endpoint_returns_deterministic_result() -> None:
    first = client.post("/api/portfolio-builder/build", json=_payload())
    second = client.post("/api/portfolio-builder/build", json=_payload())

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json() == second.json()
    body = first.json()
    assert body["builder_version"] == "1.6.0"
    assert body["rule_set_version"] == "1.0"
    assert body["can_apply"] is True
    assert body["selected_allocation_bps"] is not None
    assert sum(item["weight_bps"] for item in body["selected_allocation_bps"]) == 10000
    assert body["proposed_instruments"]


def test_builder_endpoint_rejects_incomplete_questionnaire() -> None:
    payload = _payload()
    payload.pop("goal")

    response = client.post("/api/portfolio-builder/build", json=payload)

    assert response.status_code == 422


def test_builder_endpoint_returns_blocker_response() -> None:
    response = client.post(
        "/api/portfolio-builder/build",
        json=_payload(time_horizon="under_2"),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["can_apply"] is False
    assert body["archetype_id"] is None
    assert body["selected_allocation_bps"] is None
    assert body["proposed_instruments"] == []
    assert any(
        item["rule_id"] == "HORIZON_UNDER_2_BLOCKER"
        for item in body["triggered_blockers"]
    )


def test_builder_endpoint_mutual_fund_only_cannot_apply_etfs() -> None:
    response = client.post(
        "/api/portfolio-builder/build",
        json=_payload(product_preference="index_mutual_funds_only"),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["can_apply"] is False
    assert body["proposed_instruments"] == []
    assert all(
        item["vehicle_type"] == "index_mutual_fund"
        for item in body["alternative_instruments"]
    )


def test_builder_endpoint_copy_avoids_advice_language() -> None:
    response = client.post("/api/portfolio-builder/build", json=_payload())
    text = str(response.json()).lower()

    prohibited = (
        "recommended portfolio",
        "best portfolio",
        "suitable investment",
        "you should invest",
        "safe allocation",
        "guaranteed protection",
    )
    assert all(phrase not in text for phrase in prohibited)
