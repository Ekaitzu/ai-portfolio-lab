import json
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
import pytest
from backend.api import services
from backend.api.errors import (
    AdjustedPriceUnavailableApiError,
    CacheCorruptError,
    CacheMetadataMismatchError,
    CacheUnavailableError,
    ExternalDataError,
    InvalidExactSeriesError,
    NoCommonEffectiveRangeError,
    ProviderDataUnusableError,
    StartCoverageUnavailableError,
)
from backend.api.schemas.backtest import BacktestRequest
from backend.api.schemas.readiness import DataReadinessRequest
from backend.api.services import check_data_readiness, load_price_data_for_request

from ai_portfolio_lab.data.cache import (
    build_cache_key,
    get_cache_dir,
    get_cache_metadata_path,
    save_price_frame,
)
from ai_portfolio_lab.data.loaders import AdjustedPriceUnavailableError
from fixtures import make_test_price_frame


def _request(
    *,
    data_mode: str = "auto",
    symbols: list[str] | None = None,
    start_date: str = "2024-01-02",
    end_date: str = "2024-01-31",
    benchmark_symbol: str | None = "SPY",
    reporting_currency: str | None = None,
) -> BacktestRequest:
    selected = symbols or ["SPY", "QQQ"]
    weights = {symbol: 1 / len(selected) for symbol in selected}
    return BacktestRequest(
        symbols=selected,
        start_date=start_date,
        end_date=end_date,
        weights=weights,
        initial_capital=10_000,
        benchmark_symbol=benchmark_symbol,
        data_mode=data_mode,
        reporting_currency=reporting_currency,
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


def _fake_fx_download(
    monkeypatch: pytest.MonkeyPatch,
    *,
    rates: list[float] | None = None,
) -> list[str]:
    calls: list[str] = []

    def fake_download_fx_history(
        provider_symbol: str,
        start: object,
        end: object,
        interval: str,
    ) -> pd.DataFrame:
        calls.append(provider_symbol)
        assert interval == "1d"
        dates = pd.date_range(start=start, end=end, name="date")
        values = rates if rates is not None else [2.0 for _ in dates]
        if len(values) != len(dates):
            values = [
                values[min(index, len(values) - 1)] for index, _ in enumerate(dates)
            ]
        return pd.DataFrame({provider_symbol: values}, index=dates)

    monkeypatch.setattr(
        "backend.api.services.download_fx_history",
        fake_download_fx_history,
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
    assert second.data_source.price_policy_version == "1.0"
    assert second.data_source.price_field == "Adj Close"
    assert second.data_source.adjustment_basis == "provider_adjusted_close"
    assert second.data_source.distributions_adjusted is True
    assert second.data_source.splits_adjusted is True
    assert second.data_source.series_kind == "provider_adjusted_market_price"
    assert second.data_source.effective_start_date == "2024-01-02"
    assert second.data_source.effective_end_date == "2024-01-31"
    assert second.data_source.validation_policy == "real_market_data_v1"
    pd.testing.assert_frame_equal(first.prices, second.prices, check_freq=False)


def test_usd_legacy_prices_are_converted_to_reporting_currency_before_returns(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))

    def fake_download_price_history(
        symbols: list[str],
        start: object,
        end: object,
        interval: str,
    ) -> pd.DataFrame:
        _ = start, end, interval
        dates = pd.to_datetime(["2024-01-02", "2024-01-03"])
        return pd.DataFrame({symbols[0]: [100.0, 110.0]}, index=dates)

    monkeypatch.setattr(
        "backend.api.services.download_price_history",
        fake_download_price_history,
    )
    fx_calls = _fake_fx_download(monkeypatch, rates=[2.0, 2.0])

    context = load_price_data_for_request(
        _request(
            symbols=["SPY"],
            benchmark_symbol=None,
            start_date="2024-01-02",
            end_date="2024-01-03",
            reporting_currency="EUR",
        )
    )

    assert fx_calls == ["EURUSD=X"]
    assert context.data_source.reporting_currency == "EUR"
    assert context.data_source.native_currencies == {"SPY": "USD"}
    assert context.data_source.fx_conversions[0].conversion_method == "inverse"
    assert context.prices["SPY"].tolist() == [50.0, 55.0]


def test_cache_only_fx_miss_fails_without_provider_contact(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    _fake_download_counter(monkeypatch)
    load_price_data_for_request(
        _request(
            data_mode="auto",
            symbols=["SPY"],
            benchmark_symbol=None,
            reporting_currency="USD",
        )
    )

    def unexpected_fx_download(*_args: object, **_kwargs: object) -> pd.DataFrame:
        raise AssertionError("cache-only FX must not contact provider")

    monkeypatch.setattr(
        "backend.api.services.download_fx_history",
        unexpected_fx_download,
    )

    with pytest.raises(CacheUnavailableError, match="FX"):
        load_price_data_for_request(
            _request(
                data_mode="cache_only",
                symbols=["SPY"],
                benchmark_symbol=None,
                reporting_currency="EUR",
            )
        )


def test_weekend_requested_boundaries_normalize_to_market_observations(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    _fake_download_counter(monkeypatch)

    context = load_price_data_for_request(
        _request(
            data_mode="auto",
            symbols=["SPY"],
            start_date="2024-01-07",
            end_date="2024-01-14",
        )
    )

    assert context.data_source.effective_start_date == "2024-01-08"
    assert context.data_source.effective_end_date == "2024-01-12"
    assert list(context.prices.index) == [
        pd.Timestamp("2024-01-08"),
        pd.Timestamp("2024-01-09"),
        pd.Timestamp("2024-01-10"),
        pd.Timestamp("2024-01-11"),
        pd.Timestamp("2024-01-12"),
    ]


def test_crypto_weekend_boundaries_use_crypto_observation_dates(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))

    def crypto_download(
        symbols: list[str],
        start: object,
        end: object,
        interval: str,
    ) -> pd.DataFrame:
        dates = pd.date_range(start=start, end=end, name="date")
        return pd.DataFrame(
            {symbols[0]: [100.0 + index for index in range(len(dates))]},
            index=dates,
        )

    monkeypatch.setattr(
        "backend.api.services.download_price_history",
        crypto_download,
    )

    context = load_price_data_for_request(
        _request(
            data_mode="auto",
            symbols=["BTC-USD"],
            start_date="2024-01-06",
            end_date="2024-01-07",
            benchmark_symbol=None,
        )
    )

    assert context.data_source.effective_start_date == "2024-01-06"
    assert context.data_source.effective_end_date == "2024-01-07"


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


def test_cache_only_rejects_incompatible_price_policy(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    _fake_download_counter(monkeypatch)
    request = _request(data_mode="auto")
    load_price_data_for_request(request)

    key = build_cache_key(request.symbols, request.start_date, request.end_date)
    metadata_path = get_cache_metadata_path(get_cache_dir("processed", tmp_path) / key)
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    metadata["price_policy_version"] = "0.9"
    metadata_path.write_text(json.dumps(metadata), encoding="utf-8")

    with pytest.raises(CacheMetadataMismatchError, match="price-policy"):
        load_price_data_for_request(_request(data_mode="cache_only"))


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


def test_adjusted_price_unavailable_maps_to_typed_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))

    def missing_adjusted_prices(
        _symbols: list[str],
        *,
        start: object,
        end: object,
        interval: str,
    ) -> pd.DataFrame:
        _ = start, end, interval
        raise AdjustedPriceUnavailableError("Adj Close missing.")

    monkeypatch.setattr(
        "backend.api.services.download_price_history",
        missing_adjusted_prices,
    )

    with pytest.raises(AdjustedPriceUnavailableApiError) as exc_info:
        load_price_data_for_request(_request(data_mode="auto"))

    assert exc_info.value.code == "ADJUSTED_PRICE_UNAVAILABLE"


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

    with pytest.raises(StartCoverageUnavailableError, match="starts materially"):
        load_price_data_for_request(_request(data_mode="auto"))


def test_no_common_effective_range_raises_typed_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))

    def separated_download(
        symbols: list[str],
        start: object,
        end: object,
        interval: str,
    ) -> pd.DataFrame:
        _ = start, end, interval
        index = pd.DatetimeIndex(
            ["2024-01-04", "2024-01-10", "2024-01-11", "2024-01-17"],
            name="date",
        )
        return pd.DataFrame(
            {
                symbols[0]: [100.0, 101.0, None, None],
                symbols[1]: [None, None, 200.0, 201.0],
            },
            index=index,
        )

    monkeypatch.setattr(
        "backend.api.services.download_price_history",
        separated_download,
    )

    with pytest.raises(NoCommonEffectiveRangeError):
        load_price_data_for_request(
            _request(data_mode="auto", start_date="2024-01-04", end_date="2024-01-17")
        )


def test_internal_gap_detection_rejects_suspicious_provider_gap(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))

    def gappy_download(
        symbols: list[str],
        start: object,
        end: object,
        interval: str,
    ) -> pd.DataFrame:
        _ = start, end, interval
        return pd.DataFrame(
            {symbols[0]: [100.0, 101.0]},
            index=pd.DatetimeIndex(["2024-01-02", "2024-01-17"], name="date"),
        )

    monkeypatch.setattr(
        "backend.api.services.download_price_history",
        gappy_download,
    )

    with pytest.raises(InvalidExactSeriesError, match="suspicious internal gap"):
        load_price_data_for_request(
            _request(data_mode="auto", symbols=["SPY"], end_date="2024-01-17")
        )


def test_readiness_check_only_reports_fetch_required(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))

    result = check_data_readiness(
        DataReadinessRequest(**_request(data_mode="auto").model_dump())
    )

    assert result.ready is False
    assert result.status == "fetch_required"
    assert result.records[0].readiness_status == "fetch_required"


def test_readiness_fetch_if_needed_fetches_and_reports_ready(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PORTFOLIO_LAB_CACHE_DIR", str(tmp_path))
    _fake_download_counter(monkeypatch)
    payload = _request(data_mode="auto").model_dump()
    payload["fetch_policy"] = "fetch_if_needed"

    result = check_data_readiness(DataReadinessRequest(**payload))

    assert result.ready is True
    assert result.status == "ready"
    assert {record.readiness_status for record in result.records} == {"ready_fetched"}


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
