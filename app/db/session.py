from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings

_engine = None
_session_factory = None


def make_engine(url: str):
    settings = get_settings()
    kwargs = {"pool_pre_ping": True} if not url.startswith("sqlite") else {}
    if url.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
        if ":memory:" in url:
            from sqlalchemy.pool import StaticPool

            kwargs["poolclass"] = StaticPool
    return create_engine(url, **kwargs)


def init_engine(url: str | None = None) -> None:
    """(Re)initialise the global engine. Used at startup and by tests."""
    global _engine, _session_factory
    target_url = url or get_settings().database_url
    _engine = make_engine(target_url)
    _session_factory = sessionmaker(bind=_engine, autoflush=False, autocommit=False)


def get_engine():
    if _engine is None:
        init_engine()
    return _engine


def get_session_factory():
    if _session_factory is None:
        init_engine()
    return _session_factory


def get_db() -> Generator[Session, None, None]:
    session = get_session_factory()()
    try:
        yield session
    finally:
        session.close()


def create_all() -> None:
    from app.db.base import Base
    from app.models import candidate, resume, assessment, question, answer, evaluation  # noqa: F401

    Base.metadata.create_all(bind=get_engine())
