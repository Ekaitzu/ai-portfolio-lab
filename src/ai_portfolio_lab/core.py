"""Core metadata helpers for the AI Portfolio Lab skeleton."""

from dataclasses import dataclass

APP_NAME = "AI Portfolio Lab"
APP_VERSION = "0.2.0"


@dataclass(frozen=True)
class AppMetadata:
    """Display metadata for the placeholder application."""

    name: str
    version: str
    summary: str


def get_app_metadata() -> AppMetadata:
    """Return static metadata for the v0.1 application shell."""
    return AppMetadata(
        name=APP_NAME,
        version=APP_VERSION,
        summary="Educational portfolio analysis lab with an initial data engine.",
    )
