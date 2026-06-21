from datetime import UTC, datetime

import pandas as pd
import pytest
from backend.api import services
from backend.api.errors import (
    CacheCorruptError,
    CacheUnavailableError,
    ExternalDataError,
    ProviderDataUnusableError,
)
from backend.api.schemas.backtest import BacktestRequest
from backend.api.services import load_price_data_for_request

from ai_portfolio_lab.data import make_demo_price_frame
from ai_portfolio_lab.data.cache import (
    CACHE_FORMAT_VERSION,
    CacheMetadata,
    build_cache_key,
    get_cache_dir,
    get_cache_metadata_path,
    save_price_frame,
    save_price_frame_with_metadata,
)


def _request(
    *,
    data_mode: str = "demo",
    symbols: list[str] | None = None,
    start_date: str = "2024-01-01",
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
        return make_demo_price_frame(symbols, start=start, end=end)

    monkeypatch.setattr(
        "backend.api.services.download_price_history",
        fake_download_price_history,
    )
    return calls


def test_data_service_demo_mode_is_offline_and_deterministic() -> None:
    left = load_price_data_for_request(_request(data_mode="demo"))
    right = load_price_data_for_request(_request(data_mode="demo"))

    pd.testing.assert_frame_equal(left.prices, right.prices)
    assert left.data_source.actual_source == "demo"
    assert left.data_source.provider is None
    assert left.data_source.cache_hit is False


def test_data_service_live_fetch_writes_and_reuses_cache(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    calls = 0

    def fake_download_price_history(
        symbols: list[str],
        start: object,
        end: object,
        interval: str,
    ) -> pd.DataFrame:
        nonlocal calls
        calls += 1
        assert interval == "1d"
        return make_demo_price_frame(symbols, start=start, end=end)

    monkeypatch.setattr(
        "backend.api.services.download_price_history",
        fake_download_price_history,
    )

    first = load_price_data_for_request(_request(data_mode="live"))
    second = load_price_data_for_request(_request(data_mode="live"))

    assert calls == 1
    assert first.data_source.actual_source == "live"
    assert first.data_source.cache_hit is False
    assert second.data_source.actual_source == "cache"
    assert second.data_source.cache_hit is True
    pd.testing.assert_frame_equal(first.prices, second.prices, check_freq=False)


def test_data_service_recent_cache_within_ttl_is_reused(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    calls = _fake_download_counter(monkeypatch)
    request = _request(
        data_mode="live",
        start_date="2026-06-15",
        end_date="2026-06-20",
    )

    _set_now(monkeypatch, datetime(2026, 6, 21, 12, tzinfo=UTC))
    first = load_price_data_for_request(request)
    _set_now(monkeypatch, datetime(2026, 6, 22, 11, tzinfo=UTC))
    second = load_price_data_for_request(request)

    assert len(calls) == 1
    assert second.data_source.actual_source == "cache"
    assert second.data_source.cache_hit is True
    assert second.data_source.retrieved_at == first.data_source.retrieved_at


def test_data_service_recent_cache_beyond_ttl_is_refreshed(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    calls = _fake_download_counter(monkeypatch)
    request = _request(
        data_mode="live",
        start_date="2026-06-15",
        end_date="2026-06-20",
    )

    _set_now(monkeypatch, datetime(2026, 6, 21, 12, tzinfo=UTC))
    first = load_price_data_for_request(request)
    _set_now(monkeypatch, datetime(2026, 6, 22, 13, 1, tzinfo=UTC))
    second = load_price_data_for_request(request)

    assert len(calls) == 2
    assert first.data_source.retrieved_at == "2026-06-21T12:00:00Z"
    assert second.data_source.actual_source == "live"
    assert second.data_source.cache_hit is False
    assert second.data_source.retrieved_at == "2026-06-22T13:01:00Z"


def test_data_service_historical_closed_range_cache_is_reused_without_expiry(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    calls = _fake_download_counter(monkeypatch)
    request = _request(
        data_mode="live",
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


def test_data_service_cache_only_accepts_old_structurally_valid_cache(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    calls = _fake_download_counter(monkeypatch)
    live_request = _request(
        data_mode="live",
        start_date="2026-06-15",
        end_date="2026-06-20",
    )
    cache_request = _request(
        data_mode="cache",
        start_date="2026-06-15",
        end_date="2026-06-20",
    )

    _set_now(monkeypatch, datetime(2026, 6, 21, 12, tzinfo=UTC))
    first = load_price_data_for_request(live_request)
    _set_now(monkeypatch, datetime(2026, 8, 1, 12, tzinfo=UTC))
    second = load_price_data_for_request(cache_request)

    assert len(calls) == 1
    assert second.data_source.actual_source == "cache"
    assert second.data_source.retrieved_at == first.data_source.retrieved_at


def test_data_service_cache_only_hit_does_not_download(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))

    def fake_download_price_history(
        symbols: list[str],
        start: object,
        end: object,
        interval: str,
    ) -> pd.DataFrame:
        return make_demo_price_frame(symbols, start=start, end=end)

    monkeypatch.setattr(
        "backend.api.services.download_price_history",
        fake_download_price_history,
    )
    load_price_data_for_request(_request(data_mode="live", symbols=["SPY", "QQQ"]))

    def unexpected_download(*_args: object, **_kwargs: object) -> pd.DataFrame:
        raise AssertionError("cache-only mode must not download")

    monkeypatch.setattr(
        "backend.api.services.download_price_history",
        unexpected_download,
    )
    context = load_price_data_for_request(
        _request(data_mode="cache", symbols=["QQQ", "SPY"])
    )

    assert context.data_source.actual_source == "cache"
    assert context.data_source.cache_hit is True
    assert list(context.prices.columns) == ["QQQ", "SPY"]


def test_data_service_cache_only_miss_raises_clear_error(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))

    with pytest.raises(CacheUnavailableError, match="No saved market data"):
        load_price_data_for_request(_request(data_mode="cache"))


def test_data_service_provider_failure_does_not_fall_back_to_demo(
    tmp_path,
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
        load_price_data_for_request(_request(data_mode="live"))


def test_data_service_missing_provider_symbol_raises_clear_error(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))

    def incomplete_download(
        symbols: list[str],
        start: object,
        end: object,
        interval: str,
    ) -> pd.DataFrame:
        return make_demo_price_frame(["SPY"], start=start, end=end)

    monkeypatch.setattr(
        "backend.api.services.download_price_history",
        incomplete_download,
    )

    with pytest.raises(ProviderDataUnusableError, match="incomplete or invalid"):
        load_price_data_for_request(_request(data_mode="live"))


def test_data_service_recovers_from_corrupted_live_cache(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    request = _request(data_mode="live")
    key = build_cache_key(
        ["SPY", "QQQ"],
        request.start_date,
        request.end_date,
        provider="yfinance",
    )
    processed_path = get_cache_dir("processed", tmp_path) / key
    processed_path.parent.mkdir(parents=True)
    processed_path.write_text("not,a,price,frame\n", encoding="utf-8")

    def fake_download_price_history(
        symbols: list[str],
        start: object,
        end: object,
        interval: str,
    ) -> pd.DataFrame:
        return make_demo_price_frame(symbols, start=start, end=end)

    monkeypatch.setattr(
        "backend.api.services.download_price_history",
        fake_download_price_history,
    )
    context = load_price_data_for_request(request)

    assert context.data_source.actual_source == "live"
    assert context.data_source.warnings


def test_data_service_missing_metadata_is_not_live_cache_hit(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    request = _request(data_mode="live")
    key = build_cache_key(
        ["SPY", "QQQ"],
        request.start_date,
        request.end_date,
        provider="yfinance",
    )
    processed_path = get_cache_dir("processed", tmp_path) / key
    save_price_frame(
        make_demo_price_frame(["SPY", "QQQ"], request.start_date, request.end_date),
        processed_path,
    )
    calls = _fake_download_counter(monkeypatch)

    context = load_price_data_for_request(request)

    assert len(calls) == 1
    assert context.data_source.actual_source == "live"
    assert context.data_source.warnings


def test_data_service_cache_only_rejects_missing_metadata(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    request = _request(data_mode="cache")
    key = build_cache_key(
        ["SPY", "QQQ"],
        request.start_date,
        request.end_date,
        provider="yfinance",
    )
    processed_path = get_cache_dir("processed", tmp_path) / key
    save_price_frame(
        make_demo_price_frame(["SPY", "QQQ"], request.start_date, request.end_date),
        processed_path,
    )

    with pytest.raises(CacheCorruptError, match="could not be read"):
        load_price_data_for_request(request)


def test_data_service_cache_only_rejects_malformed_metadata(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    request = _request(data_mode="cache")
    key = build_cache_key(
        ["SPY", "QQQ"],
        request.start_date,
        request.end_date,
        provider="yfinance",
    )
    processed_path = get_cache_dir("processed", tmp_path) / key
    save_price_frame(
        make_demo_price_frame(["SPY", "QQQ"], request.start_date, request.end_date),
        processed_path,
    )
    get_cache_metadata_path(processed_path).write_text("{not json", encoding="utf-8")

    with pytest.raises(CacheCorruptError, match="could not be read"):
        load_price_data_for_request(request)


def test_data_service_cache_only_rejects_incompatible_metadata(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    request = _request(data_mode="cache")
    key = build_cache_key(
        ["SPY", "QQQ"],
        request.start_date,
        request.end_date,
        provider="yfinance",
    )
    processed_path = get_cache_dir("processed", tmp_path) / key
    prices = make_demo_price_frame(["SPY", "QQQ"], request.start_date, request.end_date)
    save_price_frame_with_metadata(
        prices,
        processed_path,
        CacheMetadata(
            format_version=CACHE_FORMAT_VERSION,
            provider="other-provider",
            interval="1d",
            requested_symbols=["QQQ", "SPY"],
            requested_start_date=str(request.start_date),
            requested_end_date=str(request.end_date),
            actual_start_date="2024-01-01",
            actual_end_date="2024-01-31",
            retrieved_at="2024-01-31T12:00:00Z",
        ),
    )

    with pytest.raises(CacheCorruptError, match="could not be read"):
        load_price_data_for_request(request)


def test_data_service_cache_only_rejects_corrupted_cache(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    request = _request(data_mode="cache")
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
