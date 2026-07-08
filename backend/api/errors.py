"""Shared HTTP error helpers for API routes."""

from fastapi import HTTPException

from ai_portfolio_lab.data import DataValidationError


class ApiDomainError(Exception):
    """Base class for expected API-domain errors."""

    status_code = 400
    code = "BAD_REQUEST"

    def __init__(
        self,
        message: str,
        *,
        instrument_id: str | None = None,
        requested_start_date: str | None = None,
        requested_end_date: str | None = None,
        available_start_date: str | None = None,
        available_end_date: str | None = None,
        effective_start_date: str | None = None,
        effective_end_date: str | None = None,
        retryable: bool = False,
        recovery_action: str | None = None,
    ) -> None:
        super().__init__(message)
        self.instrument_id = instrument_id
        self.requested_start_date = requested_start_date
        self.requested_end_date = requested_end_date
        self.available_start_date = available_start_date
        self.available_end_date = available_end_date
        self.effective_start_date = effective_start_date
        self.effective_end_date = effective_end_date
        self.retryable = retryable
        self.recovery_action = recovery_action


class ExternalDataError(ApiDomainError):
    """Raised when an external historical-data provider cannot be used."""

    status_code = 503
    code = "PROVIDER_UNAVAILABLE"


class ProviderDataUnusableError(ApiDomainError):
    """Raised when provider data is empty, incomplete, or invalid."""

    status_code = 502
    code = "PROVIDER_DATA_UNUSABLE"


class HistoricalCoverageError(ApiDomainError):
    """Raised when real observations do not cover the requested date range."""

    status_code = 422
    code = "HISTORICAL_COVERAGE_UNAVAILABLE"


class StartCoverageUnavailableError(HistoricalCoverageError):
    """Raised when a series starts too late for the requested range."""

    code = "START_COVERAGE_UNAVAILABLE"


class EndCoverageUnavailableError(HistoricalCoverageError):
    """Raised when a series ends too early for the requested range."""

    code = "END_COVERAGE_UNAVAILABLE"


class NoCommonEffectiveRangeError(HistoricalCoverageError):
    """Raised when selected instruments have no overlapping usable range."""

    code = "NO_COMMON_EFFECTIVE_RANGE"


class InsufficientObservationsError(HistoricalCoverageError):
    """Raised when too few real observations are available for analytics."""

    code = "INSUFFICIENT_OBSERVATIONS"


class ProviderTimeoutError(ExternalDataError):
    """Raised when the provider times out after bounded retries."""

    code = "PROVIDER_TIMEOUT"


class ProviderRateLimitError(ExternalDataError):
    """Raised when the provider appears to be rate limiting requests."""

    code = "PROVIDER_RATE_LIMIT"


class ProviderTemporaryFailureError(ExternalDataError):
    """Raised when a transient provider failure remains after retries."""

    code = "PROVIDER_TEMPORARY_FAILURE"


class InvalidExactSeriesError(ProviderDataUnusableError):
    """Raised when an exact series is malformed or internally incomplete."""

    code = "INVALID_EXACT_SERIES"


class UnsupportedCalendarMappingError(ApiDomainError):
    """Raised when a series cannot be classified for coverage validation."""

    status_code = 422
    code = "UNSUPPORTED_CALENDAR_MAPPING"


class CacheUnavailableError(ApiDomainError):
    """Raised when cache-only data is unavailable."""

    status_code = 404
    code = "CACHE_MISS"


class CacheCorruptError(ApiDomainError):
    """Raised when cache data exists but is unreadable or incompatible."""

    status_code = 409
    code = "CACHE_CORRUPT"


class CacheMetadataMismatchError(CacheCorruptError):
    """Raised when cache metadata does not match the requested exact series."""

    code = "CACHE_METADATA_MISMATCH"


class AdjustedPriceUnavailableApiError(ProviderDataUnusableError):
    """Raised when the required provider-adjusted price field is unavailable."""

    code = "ADJUSTED_PRICE_UNAVAILABLE"


class IncompatiblePriceBasisError(CacheMetadataMismatchError):
    """Raised when cache or series price basis differs from engine policy."""

    code = "INCOMPATIBLE_PRICE_BASIS"


class UnknownInstrumentError(ApiDomainError):
    """Raised when an instrument ID is not in the catalog."""

    status_code = 404
    code = "UNKNOWN_INSTRUMENT"


class InstrumentHistoryUnavailableError(ApiDomainError):
    """Raised when an instrument cannot be simulated with exact history."""

    status_code = 400
    code = "INSTRUMENT_HISTORY_UNAVAILABLE"


class MixedIdentifierModesError(ApiDomainError):
    """Raised when a request mixes legacy symbols and instrument IDs."""

    status_code = 400
    code = "MIXED_IDENTIFIER_MODES"


class InvalidInstrumentWeightsError(ApiDomainError):
    """Raised when weights do not match the selected identifier mode."""

    status_code = 400
    code = "INVALID_INSTRUMENT_WEIGHTS"


class InvalidAuxiliaryInstrumentError(ApiDomainError):
    """Raised when benchmark or defensive IDs do not match identifier mode."""

    status_code = 400
    code = "INVALID_AUXILIARY_INSTRUMENT"


class UnsupportedCurrencyConversionApiError(ApiDomainError):
    """Raised when no verified FX mapping supports a conversion."""

    status_code = 422
    code = "UNSUPPORTED_CURRENCY_CONVERSION"


class FxRateUnavailableApiError(ExternalDataError):
    """Raised when a required FX provider series cannot be fetched."""

    status_code = 503
    code = "FX_RATE_UNAVAILABLE"


class FxCoverageInsufficientApiError(HistoricalCoverageError):
    """Raised when FX observations do not cover valuation dates."""

    code = "FX_COVERAGE_INSUFFICIENT"


class FxCurrencyMismatchApiError(ProviderDataUnusableError):
    """Raised when provider/catalog currency metadata conflicts."""

    code = "FX_CURRENCY_MISMATCH"


class IncompleteQuestionnaireError(ApiDomainError):
    """Raised when the portfolio-builder questionnaire is incomplete."""

    status_code = 422
    code = "INCOMPLETE_QUESTIONNAIRE"


class InvalidAnswerCombinationError(ApiDomainError):
    """Raised when questionnaire answers contradict each other invalidly."""

    status_code = 422
    code = "INVALID_ANSWER_COMBINATION"


class NoEligibleInstrumentForExposureError(ApiDomainError):
    """Raised when no catalog instrument can represent an exposure target."""

    status_code = 422
    code = "NO_ELIGIBLE_INSTRUMENT_FOR_EXPOSURE"


class InvalidGeneratedAllocationError(ApiDomainError):
    """Raised when the builder creates an invalid allocation."""

    status_code = 500
    code = "INVALID_GENERATED_ALLOCATION"


class IncompatibleCatalogVersionError(ApiDomainError):
    """Raised when builder rules cannot work with the current catalog."""

    status_code = 409
    code = "INCOMPATIBLE_CATALOG_VERSION"


KNOWN_DOMAIN_ERRORS = (ApiDomainError, DataValidationError, KeyError, ValueError)


def bad_request_from_exception(exc: Exception) -> HTTPException:
    """Convert known domain/data errors into a client-safe response."""
    detail = str(exc)
    if isinstance(exc, KeyError):
        detail = f"Missing required field or asset: {exc}"
    if isinstance(exc, ApiDomainError):
        payload: dict[str, object] = {
            "code": exc.code,
            "message": detail,
            "retryable": exc.retryable,
        }
        optional_fields = {
            "instrument_id": exc.instrument_id,
            "requested_start_date": exc.requested_start_date,
            "requested_end_date": exc.requested_end_date,
            "available_start_date": exc.available_start_date,
            "available_end_date": exc.available_end_date,
            "effective_start_date": exc.effective_start_date,
            "effective_end_date": exc.effective_end_date,
            "recovery_action": exc.recovery_action,
        }
        payload.update(
            {key: value for key, value in optional_fields.items() if value is not None}
        )
        return HTTPException(
            status_code=exc.status_code,
            detail=payload,
        )
    return HTTPException(
        status_code=400,
        detail=detail or "Request could not be processed.",
    )
