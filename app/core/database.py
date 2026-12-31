"""
Database engine and session handling.

SQLModel sits on top of SQLAlchemy, so all the usual SQLAlchemy engine
options apply. Session creation is exposed as a generator so it can be used
directly as a FastAPI dependency (see `app.api.deps`).
"""
from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine

from app.core.config import settings

# `connect_args` is only needed for SQLite so it plays nicely with FastAPI's
# threaded test client / multiple worker threads. It's a no-op for other
# database backends.
connect_args = (
    {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}
)

engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DATABASE_ECHO,
    connect_args=connect_args,
)


def init_db() -> None:
    """
    Create database tables.

    In production, prefer a migration tool (e.g. Alembic) over this function.
    It's kept here for boilerplate simplicity and local development speed.
    """
    # Import models so they're registered on SQLModel.metadata before
    # create_all is called.
    from app.models import product  # noqa: F401

    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    """Yield a database session, ensuring it's closed after each request."""
    with Session(engine) as session:
        yield session
