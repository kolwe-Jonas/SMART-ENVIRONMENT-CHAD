"""SQLite storage for the unified WASH dataset (standard library plus pandas)."""
from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "processed" / "smart_environment.db"
TABLE = "observations"


def save_observations(frame: pd.DataFrame, db_path: Path = DEFAULT_DB_PATH) -> None:
    """Replace the observations table; (indicator, location, year) must be unique."""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as connection:
        with connection:
            frame.to_sql(TABLE, connection, if_exists="replace", index=False)
            connection.execute(
                f"CREATE UNIQUE INDEX IF NOT EXISTS idx_{TABLE}_key ON {TABLE}(indicator, location, year)"
            )


def load_observations(
    db_path: Path = DEFAULT_DB_PATH,
    indicator: str | None = None,
    location: str | None = None,
) -> pd.DataFrame:
    """Read observations, optionally filtered by indicator and/or location."""
    db_path = Path(db_path)
    if not db_path.exists():
        raise FileNotFoundError(f"Database not found: {db_path}. Run tools/build_dataset.py first.")
    clauses: list[str] = []
    params: list[str] = []
    if indicator is not None:
        clauses.append("indicator = ?")
        params.append(indicator)
    if location is not None:
        clauses.append("location = ?")
        params.append(location)
    where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
    query = f"SELECT * FROM {TABLE}{where} ORDER BY indicator, location, year"
    with closing(sqlite3.connect(db_path)) as connection:
        return pd.read_sql_query(query, connection, params=params)
