
import sys
from pathlib import Path

from sqlalchemy import inspect

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.database.connection import Base, engine

from app.database import models


print("\nTREKKO DATABASE INITIALIZATION")
print("=" * 55)

Base.metadata.create_all(bind=engine)

inspector = inspect(engine)

tables = inspector.get_table_names()

print("\nDATABASE TABLES")

for index, table in enumerate(tables, start=1):

    columns = inspector.get_columns(table)

    print(
        f"{index:02d}. {table} "
        f"| Columns: {len(columns)}"
    )

print("\nTotal tables:", len(tables))

print("\nDatabase initialized successfully.")
