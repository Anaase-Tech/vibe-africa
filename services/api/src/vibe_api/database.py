from __future__ import annotations

from sqlalchemy import Engine, create_engine, text


def build_engine(database_url: str | None) -> Engine | None:
    """Create the configured SQLAlchemy engine without connecting eagerly."""
    if not database_url:
        return None
    return create_engine(database_url, pool_pre_ping=True)


def verify_database_connection(engine: Engine) -> None:
    """Execute a real round-trip query or raise a SQLAlchemy exception."""
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
