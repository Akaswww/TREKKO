
import sys
from pathlib import Path

from sqlalchemy import text


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.database.connection import engine


print("\nTREKKO DATABASE CONNECTION")
print("=" * 55)


with engine.connect() as connection:

    version = connection.execute(
        text("SELECT VERSION()")
    ).scalar()

    database = connection.execute(
        text("SELECT DATABASE()")
    ).scalar()

    print("MySQL version:", version)
    print("Database:", database)
    print("Connection: SUCCESS")


print("\nTREKKO database is ready.")
