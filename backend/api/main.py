"""FastAPI application entrypoint for AI Portfolio Lab."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ai_portfolio_lab.core import APP_NAME, APP_VERSION
from backend.api.routes import (
    assets,
    backtest,
    health,
    instruments,
    portfolio_builder,
    readiness,
    risk,
    strategies,
)

LOCAL_FRONTEND_ORIGINS = (
    "http://localhost:3000",
    "http://127.0.0.1:3000",
)


def create_app() -> FastAPI:
    """Create the FastAPI application."""
    app = FastAPI(
        title=APP_NAME,
        version=APP_VERSION,
        description="JSON API for the AI Portfolio Lab web migration.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(LOCAL_FRONTEND_ORIGINS),
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health.router, prefix="/api")
    app.include_router(assets.router, prefix="/api")
    app.include_router(instruments.router, prefix="/api")
    app.include_router(portfolio_builder.router, prefix="/api")
    app.include_router(readiness.router, prefix="/api")
    app.include_router(backtest.router, prefix="/api")
    app.include_router(risk.router, prefix="/api")
    app.include_router(strategies.router, prefix="/api")
    return app


app = create_app()
