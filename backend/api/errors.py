"""Shared HTTP error helpers for API routes."""

from fastapi import HTTPException

from ai_portfolio_lab.data import DataValidationError


class ApiDomainError(Exception):
    """Base class for expected API-domain errors."""

    status_code = 400
    code = "BAD_REQUEST"

    def __init__(self, message: str) -> None:
        super().__init__(message)


class ExternalDataError(ApiDomainError):
    """Raised when an external historical-data provider cannot be used."""

    status_code = 503
    code = "PROVIDER_UNAVAILABLE"


class ProviderDataUnusableError(ApiDomainError):
    """Raised when provider data is empty, incomplete, or invalid."""

    status_code = 502
    code = "PROVIDER_DATA_UNUSABLE"


class CacheUnavailableError(ApiDomainError):
    """Raised when cache-only data is unavailable."""

    status_code = 404
    code = "CACHE_MISS"


class CacheCorruptError(ApiDomainError):
    """Raised when cache data exists but is unreadable or incompatible."""

    status_code = 409
    code = "CACHE_CORRUPT"


KNOWN_DOMAIN_ERRORS = (ApiDomainError, DataValidationError, KeyError, ValueError)


def bad_request_from_exception(exc: Exception) -> HTTPException:
    """Convert known domain/data errors into a client-safe response."""
    detail = str(exc)
    if isinstance(exc, KeyError):
        detail = f"Missing required field or asset: {exc}"
    if isinstance(exc, ApiDomainError):
        return HTTPException(
            status_code=exc.status_code,
            detail={"code": exc.code, "message": detail},
        )
    return HTTPException(
        status_code=400,
        detail=detail or "Request could not be processed.",
    )
