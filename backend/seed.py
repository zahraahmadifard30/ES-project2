"""Create the database schema and load the demo data.

The script is idempotent: running it again adds only missing rows.
Use --reset to drop every table first (all local data is lost).

Run from the repository root:

    py backend/seed.py
    py backend/seed.py --reset
"""

import argparse
import asyncio
import os
import sys

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BACKEND_DIR)
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app import models  # noqa: E402, F401  (register mappers before drop/create)
from app.core.database import Base, SessionLocal, create_schema, engine  # noqa: E402
from app.db.seed import catalog_count, seed_database  # noqa: E402


async def run(reset: bool) -> int:
    if reset:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
    await create_schema()
    async with SessionLocal() as session:
        await seed_database(session)
        books = await catalog_count(session)
    await engine.dispose()
    return books


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed the Digital Library database.")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="drop all tables before seeding (deletes local data)",
    )
    args = parser.parse_args()

    books = asyncio.run(run(args.reset))
    print(f"Database ready: {books} books.")
    print("Demo user:  sara@example.com / password123")
    print("Demo admin: admin@example.com / admin12345")


if __name__ == "__main__":
    main()
