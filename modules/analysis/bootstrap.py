"""Build the dataset on first use when the SQLite database is missing."""
from __future__ import annotations

from pathlib import Path

from modules.analysis.dataset import build_dataset
from modules.services import sdg, storage, worldbank


def ensure_dataset(db_path: Path = storage.DEFAULT_DB_PATH) -> bool:
    """Make sure the database exists; return True if it had to be built.

    Raises on network or data errors (requests exceptions, SdgApiError, WorldBankError, DatasetError).
    """
    db_path = Path(db_path)
    if db_path.exists():
        return False
    data = build_dataset(worldbank.fetch_all("TCD"), sdg.fetch_all())
    storage.save_observations(data, db_path)
    return True
