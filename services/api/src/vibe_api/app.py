from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Response, status
from sqlalchemy import Engine
from sqlalchemy.exc import SQLAlchemyError

from vibe_api.config import Settings
from vibe_api.database import build_engine, verify_database_connection


def create_app(
    settings: Settings | None = None,
    *,
    engine: Engine | None = None,
) -> FastAPI:
    resolved_settings = settings or Settings()
    resolved_engine = engine or build_engine(resolved_settings.database_url_value())

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        if resolved_engine is not None:
            resolved_engine.dispose()

    app = FastAPI(
        title=resolved_settings.app_name,
        version=resolved_settings.app_version,
        docs_url="/docs" if resolved_settings.environment != "production" else None,
        redoc_url=None,
        openapi_url="/openapi.json" if resolved_settings.environment != "production" else None,
        lifespan=lifespan,
    )
    app.state.settings = resolved_settings
    app.state.database_engine = resolved_engine

    @app.get("/health/live", tags=["health"])
    def liveness() -> dict[str, str]:
        return {"status": "alive", "service": "vibe-africa-api"}

    @app.get("/health/ready", tags=["health"])
    def readiness(response: Response) -> dict[str, str]:
        if resolved_engine is None:
            response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
            return {"status": "not_ready", "database": "not_configured"}

        try:
            verify_database_connection(resolved_engine)
        except SQLAlchemyError:
            response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
            return {"status": "not_ready", "database": "unavailable"}

        return {"status": "ready", "database": "reachable"}

    return app
