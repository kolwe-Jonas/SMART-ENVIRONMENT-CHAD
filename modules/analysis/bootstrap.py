"""Build the dataset on first use when the SQLite database is missing."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pandas as pd
import requests

from modules.analysis.dataset import DatasetError, build_dataset
from modules.services import sdg, storage, worldbank
from modules.services.sdg import SdgApiError
from modules.services.worldbank import WorldBankError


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


SNAPSHOT_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "snapshot"
SNAPSHOT_FILE = "wash_chad_snapshot.csv"
SNAPSHOT_META_FILE = "snapshot_meta.json"
# Errors that justify falling back to the committed snapshot (sources unreachable or inconsistent).
FALLBACK_ERRORS = (requests.RequestException, SdgApiError, WorldBankError, DatasetError)


def write_snapshot(data: pd.DataFrame, generated_on: date | None = None, directory: Path = SNAPSHOT_DIR) -> None:
    """Write the reference copy of the dataset (CSV) and its metadata (date, rows, sources)."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    data.to_csv(directory / SNAPSHOT_FILE, index=False)
    sources = sorted({part for cell in data["sources"] for part in str(cell).split("; ")})
    meta = {
        "generated_on": (generated_on or date.today()).isoformat(),
        "rows": int(len(data)),
        "sources": sources,
    }
    (directory / SNAPSHOT_META_FILE).write_text(json.dumps(meta, indent=2), encoding="utf-8")


def _snapshot_date(directory: Path) -> str:
    try:
        meta = json.loads((Path(directory) / SNAPSHOT_META_FILE).read_text(encoding="utf-8"))
        return str(meta["generated_on"])
    except (OSError, ValueError, KeyError):
        return "unknown"


def _marker(db_path: Path) -> Path:
    return Path(db_path).with_suffix(".snapshot")


def snapshot_in_use(db_path: Path = storage.DEFAULT_DB_PATH) -> str | None:
    """Return the snapshot date when the database was filled from the reference copy, else None."""
    marker = _marker(db_path)
    return marker.read_text(encoding="utf-8").strip() if marker.exists() else None


def ensure_dataset_or_snapshot(db_path: Path = storage.DEFAULT_DB_PATH, directory: Path = SNAPSHOT_DIR) -> str:
    """Return "existing", "built" or "snapshot".

    When the online sources fail, fall back to the committed reference copy; re-raise if there is none.
    """
    db_path = Path(db_path)
    if db_path.exists():
        return "existing"
    try:
        ensure_dataset(db_path)
    except FALLBACK_ERRORS:
        csv_path = Path(directory) / SNAPSHOT_FILE
        if not csv_path.exists():
            raise
        storage.save_observations(pd.read_csv(csv_path), db_path)
        _marker(db_path).write_text(_snapshot_date(directory), encoding="utf-8")
        return "snapshot"
    _marker(db_path).unlink(missing_ok=True)
    return "built"
