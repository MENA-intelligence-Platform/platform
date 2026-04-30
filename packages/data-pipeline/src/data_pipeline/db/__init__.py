"""Database engine and session factory."""

import os
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

_engine = None
_SessionLocal = None


def get_engine():  # type: ignore[return]
    global _engine
    if _engine is None:
        url = os.environ.get("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/maghreb")
        _engine = create_engine(url, pool_pre_ping=True)
    return _engine


def get_session() -> Generator[Session, None, None]:
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(bind=get_engine(), expire_on_commit=False)
    with _SessionLocal() as session:
        yield session
