"""Shared HTTP error helpers for API routes."""

from fastapi import HTTPException

from ai_portfolio_lab.data import DataValidationError

KNOWN_DOMAIN_ERRORS = (DataValidationError, KeyError, ValueError)


def bad_request_from_exception(exc: Exception) -> HTTPException:
    """Convert known domain/data errors into a client-safe 400 response."""
    detail = str(exc)
    if isinstance(exc, KeyError):
        detail = f"Missing required field or asset: {exc}"
    return HTTPException(
        status_code=400,
        detail=detail or "Request could not be processed.",
    )
