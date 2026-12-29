import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from vibe_api.app import create_app
from vibe_api.config import Settings


def test_liveness_reports_process_status_without_claiming_dependency_health() -> None:
    app = create_app(Settings(environment="test", database_url=None))

    with TestClient(app) as client:
        response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "alive", "service": "vibe-africa-api"}


def test_readiness_fails_closed_when_database_is_not_configured() -> None:
    app = create_app(Settings(environment="test", database_url=None))

    with TestClient(app) as client:
        response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json() == {"status": "not_ready", "database": "not_configured"}


def test_readiness_executes_a_real_database_query() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    app = create_app(Settings(environment="test"), engine=engine)

    with TestClient(app) as client:
        response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready", "database": "reachable"}


def test_production_settings_reject_missing_database_url() -> None:
    try:
        Settings(environment="production", database_url=None)
    except ValueError as exc:
        assert "VIBE_DATABASE_URL" in str(exc)
    else:
        raise AssertionError("Production settings must reject a missing database URL")


def test_readiness_uses_the_configured_environment_database() -> None:
    settings = Settings()
    if settings.database_url_value() is None:
        pytest.skip("VIBE_DATABASE_URL is supplied by the PostgreSQL integration job")

    app = create_app(settings)
    with TestClient(app) as client:
        response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready", "database": "reachable"}
