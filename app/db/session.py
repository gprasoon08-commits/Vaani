from collections.abc import AsyncIterator

from fastapi import Request
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.db.models import Base

# Only add fields for which old rows have a meaningful default.
ADDITIONS = {
    ("rooms", "closed_at"): "DATETIME",
    ("rooms", "status"): "VARCHAR NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'closed'))",
    ("participants", "rejoin_key_hash"): "VARCHAR",
}


def enable_foreign_keys(connection, _):
    cursor = connection.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys = ON")
    finally:
        cursor.close()


class Database:
    """One engine and session factory per application, including test apps."""

    def __init__(self, url: str):
        self.engine = create_async_engine(url, poolclass=NullPool)
        event.listen(self.engine.sync_engine, "connect", enable_foreign_keys)
        self.SessionLocal = async_sessionmaker(self.engine, expire_on_commit=False)

    async def create_tables(self) -> None:
        async with self.engine.begin() as conn:
            # SQLite's legacy transaction mode skips BEGIN for DDL.
            await conn.exec_driver_sql("BEGIN IMMEDIATE")
            await conn.run_sync(Base.metadata.create_all)
            for table in Base.metadata.sorted_tables:
                # Identifiers come exclusively from our model definitions.
                rows = await conn.exec_driver_sql(f'PRAGMA table_info("{table.name}")')
                existing = {row[1] for row in rows}
                for name in table.columns.keys():
                    if name in existing:
                        continue
                    definition = ADDITIONS.get((table.name, name))
                    if definition is None:
                        raise RuntimeError(f"Manual migration needed for {table.name}.{name}")
                    await conn.exec_driver_sql(
                        f'ALTER TABLE "{table.name}" ADD COLUMN "{name}" {definition}'
                    )
                    if (table.name, name) == ("rooms", "status") and "closed_at" in existing:
                        await conn.exec_driver_sql(
                            "UPDATE rooms SET status='closed' WHERE closed_at IS NOT NULL"
                        )


async def get_session(request: Request) -> AsyncIterator[AsyncSession]:
    async with request.app.state.db.SessionLocal() as session:
        yield session
