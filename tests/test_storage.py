"""Offline tests for the SQLite storage (temporary databases, fictional values)."""
import sqlite3

import pandas as pd
import pytest

from modules.services import storage


def _frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "indicator": ["water_safe", "water_safe", "hygiene_basic"],
            "location": ["national", "urban", "national"],
            "year": [2020, 2020, 2020],
            "value": [10.0, 12.0, 20.0],
            "unit": ["percent"] * 3,
            "nature": ["estimated"] * 3,
            "sources": ["test"] * 3,
        }
    )


def test_roundtrip(tmp_path):
    db = tmp_path / "test.db"
    storage.save_observations(_frame(), db)
    loaded = storage.load_observations(db)
    assert len(loaded) == 3
    assert set(loaded["value"]) == {10.0, 12.0, 20.0}


def test_filters(tmp_path):
    db = tmp_path / "test.db"
    storage.save_observations(_frame(), db)
    result = storage.load_observations(db, indicator="water_safe", location="urban")
    assert list(result["value"]) == [12.0]


def test_missing_database_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        storage.load_observations(tmp_path / "missing.db")


def test_duplicate_keys_are_rejected(tmp_path):
    frame = pd.concat([_frame(), _frame().iloc[[0]]], ignore_index=True)
    with pytest.raises(sqlite3.IntegrityError):
        storage.save_observations(frame, tmp_path / "dup.db")
