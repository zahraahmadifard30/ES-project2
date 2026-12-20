from sqlalchemy import event
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import StaticPool

from app.core.config import settings


class Base(DeclarativeBase):
    pass


def _connect_args() -> dict:
    if settings.DATABASE_URL.startswith("sqlite"):
        return {"check_same_thread": False}
    return {}


def _engine_kwargs() -> dict:
    kwargs: dict = {"echo": False, "pool_pre_ping": True, "connect_args": _connect_args()}
    if ":memory:" in settings.DATABASE_URL:
        # One shared connection keeps an in-memory database alive across sessions.
        kwargs["poolclass"] = StaticPool
    return kwargs


engine = create_async_engine(settings.DATABASE_URL, **_engine_kwargs())

if settings.DATABASE_URL.startswith("sqlite"):
    # SQLite ignores foreign keys unless asked; CASCADE/SET NULL must work in
    # development and tests exactly as they will on PostgreSQL.
    @event.listens_for(engine.sync_engine, "connect")
    def _enable_sqlite_foreign_keys(dbapi_connection, _record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_session() -> AsyncSession:
    async with SessionLocal() as session:
        yield session


async def create_schema() -> None:
    """Development bootstrap; Alembic baselines the production schema later."""
    from app import models  # noqa: F401  (register mappers before create_all)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
