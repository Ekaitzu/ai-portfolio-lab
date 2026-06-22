from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
import pytest
from backend.api import services
from backend.api.errors import (
    CacheCorruptError,
    CacheUnavailableError,
    ExternalDataError,
    HistoricalCoverageError,
    ProviderDataUnusableError,
)
from backend.api.schemas.backtest import BacktestRequest
from backend.api.services import load_price_data_for_request

from ai_portfolio_lab.data.cache import (
    build_cache_key,
    get_cache_dir,
    get_cache_metadata_path,
    save_price_frame,
)
from fixtures import make_test_price_frame


def _request(
    *,
    data_mode: str = "auto",
    symbols: list[str] | None = None,
    start_date: str = "2024-01-02",
    end_date: str = "2024-01-31",
) -> BacktestRequest:
    selected = symbols or ["SPY", "QQQ"]
    weights = {symbol: 1 / len(selected) for symbol in selected}
    return BacktestRequest(
        symbols=selected,
        start_date=start_date,
        end_date=end_date,
        weights=weights,
        initial_capital=10_000,
        benchmark_symbol="SPY",
        data_mode=data_mode,
    )


def _set_now(monkeypatch: pytest.MonkeyPatch, value: datetime) -> None:
    monkeypatch.setattr(services, "_utc_datetime", lambda: value)


def _fake_download_counter(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    calls: list[str] = []

    def fake_download_price_history(
        symbols: list[str],
        start: object,
        end: object,
        interval: str,
    ) -> pd.DataFrame:
        calls.append(",".join(symbols))
        assert interval == "1d"
        # Service requests provider end date + 1 day to handle exclusive providers.
        return make_test_price_frame(symbols, start=start, end=end)

    monkeypatch.setattr(
        "backend.api.services.download_price_history",
        fake_download_price_history,
    )
    return calls


def test_data_service_auto_fetch_writes_and_reuses_verified_cache(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    calls = _fake_download_counter(monkeypatch)

    first = load_price_data_for_request(_request(data_mode="auto"))
    second = load_price_data_for_request(_request(data_mode="auto"))

    assert calls == ["SPY,QQQ"]
    assert first.data_source.actual_source == "live"
    assert first.data_source.cache_hit is False
    assert second.data_source.actual_source == "cache"
    assert second.data_source.cache_hit is True
    assert (
        second.data_source.price_series_semantics == "portfolio_aligned_adjusted_close"
    )
    assert second.data_source.validation_policy == "real_market_data_v1"
    pd.testing.assert_frame_equal(first.prices, second.prices, check_freq=False)


def test_recent_cache_within_ttl_preserves_original_retrieval_timestamp(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    calls = _fake_download_counter(monkeypatch)
    request = _request(
        data_mode="auto",
        start_date="2026-06-15",
        end_date="2026-06-19",
    )

    _set_now(monkeypatch, datetime(2026, 6, 21, 12, tzinfo=UTC))
    first = load_price_data_for_request(request)
    _set_now(monkeypatch, datetime(2026, 6, 22, 11, tzinfo=UTC))
    second = load_price_data_for_request(request)

    assert len(calls) == 1
    assert second.data_source.actual_source == "cache"
    assert second.data_source.retrieved_at == first.data_source.retrieved_at


def test_recent_cache_beyond_ttl_refreshes_and_updates_timestamp(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    calls = _fake_download_counter(monkeypatch)
    request = _request(
        data_mode="auto",
        start_date="2026-06-15",
        end_date="2026-06-19",
    )

    _set_now(monkeypatch, datetime(2026, 6, 21, 12, tzinfo=UTC))
    first = load_price_data_for_request(request)
    _set_now(monkeypatch, datetime(2026, 6, 22, 13, 1, tzinfo=UTC))
    second = load_price_data_for_request(request)

    assert len(calls) == 2
    assert first.data_source.retrieved_at == "2026-06-21T12:00:00Z"
    assert second.data_source.actual_source == "live"
    assert second.data_source.retrieved_at == "2026-06-22T13:01:00Z"


def test_historical_closed_range_cache_is_reused_without_expiry(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    calls = _fake_download_counter(monkeypatch)
    request = _request(
        data_mode="auto",
        start_date="2026-05-15",
        end_date="2026-06-01",
    )

    _set_now(monkeypatch, datetime(2026, 6, 21, 12, tzinfo=UTC))
    first = load_price_data_for_request(request)
    _set_now(monkeypatch, datetime(2026, 8, 1, 12, tzinfo=UTC))
    second = load_price_data_for_request(request)

    assert len(calls) == 1
    assert second.data_source.actual_source == "cache"
    assert second.data_source.retrieved_at == first.data_source.retrieved_at


def test_cache_only_accepts_old_verified_cache_without_download(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    calls = _fake_download_counter(monkeypatch)
    live_request = _request(
        data_mode="auto",
        start_date="2026-06-15",
        end_date="2026-06-19",
    )
    cache_request = _request(
        data_mode="cache_only",
        start_date="2026-06-15",
        end_date="2026-06-19",
    )

    _set_now(monkeypatch, datetime(2026, 6, 21, 12, tzinfo=UTC))
    first = load_price_data_for_request(live_request)
    _set_now(monkeypatch, datetime(2026, 8, 1, 12, tzinfo=UTC))
    second = load_price_data_for_request(cache_request)

    assert len(calls) == 1
    assert second.data_source.actual_source == "cache"
    assert second.data_source.retrieved_at == first.data_source.retrieved_at


def test_cache_only_hit_is_symbol_order_independent(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    _fake_download_counter(monkeypatch)
    load_price_data_for_request(_request(data_mode="auto", symbols=["SPY", "QQQ"]))

    def unexpected_download(*_args: object, **_kwargs: object) -> pd.DataFrame:
        raise AssertionError("cache-only mode must not download")

    monkeypatch.setattr(
        "backend.api.services.download_price_history",
        unexpected_download,
    )
    context = load_price_data_for_request(
        _request(data_mode="cache_only", symbols=["QQQ", "SPY"])
    )

    assert context.data_source.actual_source == "cache"
    assert context.data_source.cache_hit is True
    assert list(context.prices.columns) == ["QQQ", "SPY"]


def test_cache_only_miss_raises_clear_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))

    with pytest.raises(CacheUnavailableError, match="No saved market data"):
        load_price_data_for_request(_request(data_mode="cache_only"))


def test_provider_failure_does_not_fall_back_to_synthetic_data(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))

    def failing_download(*_args: object, **_kwargs: object) -> pd.DataFrame:
        raise RuntimeError("network unavailable")

    monkeypatch.setattr(
        "backend.api.services.download_price_history",
        failing_download,
    )

    with pytest.raises(ExternalDataError, match="Live market data could not"):
        load_price_data_for_request(_request(data_mode="auto"))


def test_missing_provider_symbol_raises_clear_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))

    def incomplete_download(
        symbols: list[str],
        start: object,
        end: object,
        interval: str,
    ) -> pd.DataFrame:
        return make_test_price_frame(["SPY"], start=start, end=end)

    monkeypatch.setattr(
        "backend.api.services.download_price_history",
        incomplete_download,
    )

    with pytest.raises(ProviderDataUnusableError, match="incomplete or invalid"):
        load_price_data_for_request(_request(data_mode="auto"))


def test_incomplete_requested_coverage_raises_typed_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))

    def incomplete_coverage(
        symbols: list[str],
        start: object,
        end: object,
        interval: str,
    ) -> pd.DataFrame:
        _ = start, interval
        return make_test_price_frame(symbols, start="2024-01-10", end=end)

    monkeypatch.setattr(
        "backend.api.services.download_price_history",
        incomplete_coverage,
    )

    with pytest.raises(HistoricalCoverageError, match="First valid observation"):
        load_price_data_for_request(_request(data_mode="auto"))


def test_missing_metadata_is_not_auto_cache_hit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    request = _request(data_mode="auto")
    key = build_cache_key(
        ["SPY", "QQQ"],
        request.start_date,
        request.end_date,
        provider="yfinance",
    )
    processed_path = get_cache_dir("processed", tmp_path) / key
    save_price_frame(
        make_test_price_frame(["SPY", "QQQ"], request.start_date, request.end_date),
        processed_path,
    )
    calls = _fake_download_counter(monkeypatch)

    context = load_price_data_for_request(request)

    assert len(calls) == 1
    assert context.data_source.actual_source == "live"
    assert context.data_source.warnings


def test_cache_only_rejects_unverifiable_legacy_cache(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    request = _request(data_mode="cache_only")
    key = build_cache_key(
        ["SPY", "QQQ"],
        request.start_date,
        request.end_date,
        provider="yfinance",
    )
    processed_path = get_cache_dir("processed", tmp_path) / key
    save_price_frame(
        make_test_price_frame(["SPY", "QQQ"], request.start_date, request.end_date),
        processed_path,
    )

    with pytest.raises(CacheCorruptError, match="could not be read"):
        load_price_data_for_request(request)


def test_cache_only_rejects_malformed_metadata(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    request = _request(data_mode="cache_only")
    key = build_cache_key(
        ["SPY", "QQQ"],
        request.start_date,
        request.end_date,
        provider="yfinance",
    )
    processed_path = get_cache_dir("processed", tmp_path) / key
    save_price_frame(
        make_test_price_frame(["SPY", "QQQ"], request.start_date, request.end_date),
        processed_path,
    )
    get_cache_metadata_path(processed_path).write_text("{not json", encoding="utf-8")

    with pytest.raises(CacheCorruptError, match="could not be read"):
        load_price_data_for_request(request)


def test_cache_only_rejects_corrupted_cache(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    request = _request(data_mode="cache_only")
    key = build_cache_key(
        ["SPY", "QQQ"],
        request.start_date,
        request.end_date,
        provider="yfinance",
    )
    processed_path = get_cache_dir("processed", tmp_path) / key
    processed_path.parent.mkdir(parents=True)
    processed_path.write_text("not,a,price,frame\n", encoding="utf-8")

    with pytest.raises(CacheCorruptError, match="could not be read"):
        load_price_data_for_request(request)


def test_production_modules_do_not_import_or_expose_demo_generation() -> None:
    production_files = list(Path("backend").rglob("*.py")) + list(
        Path("src/ai_portfolio_lab").rglob("*.py")
    )
    for path in production_files:
        text = path.read_text(encoding="utf-8")
        assert "make_demo_price_frame" not in text
        assert "ai_portfolio_lab.data.demo" not in text
