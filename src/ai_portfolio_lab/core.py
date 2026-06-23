"""Core metadata helpers for AI Portfolio Lab."""

from dataclasses import dataclass

from ai_portfolio_lab.engine_metadata import APPLICATION_VERSION

APP_NAME = "AI Portfolio Lab"
APP_VERSION = APPLICATION_VERSION


@dataclass(frozen=True)
class AppMetadata:
    """Display metadata for the placeholder application."""

    name: str
    version: str
    summary: str


def get_app_metadata() -> AppMetadata:
    """Return static metadata for the application shell."""
    return AppMetadata(
        name=APP_NAME,
        version=APP_VERSION,
        summary=(
            "Educational portfolio analysis lab with a FastAPI and Next.js "
            "guided explainable web product, educational portfolio builder, "
            "real-market-data readiness checks, live/cache data support, and "
            "a real-instrument catalog."
        ),
    )
