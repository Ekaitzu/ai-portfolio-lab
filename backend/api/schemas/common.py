"""Common API schemas."""

from pydantic import BaseModel, ConfigDict


class ApiModel(BaseModel):
    """Base schema using strict assignment-friendly configuration."""

    model_config = ConfigDict(extra="forbid")


class HealthResponse(ApiModel):
    """API health response."""

    name: str
    version: str
    status: str


class AssetsResponse(ApiModel):
    """Selectable example assets response."""

    assets: list[str]
