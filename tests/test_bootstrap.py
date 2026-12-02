"""Offline tests for ensure_dataset (the network is mocked; values are fictional)."""
import pandas as pd

from modules.analysis import bootstrap
from modules.services import storage


def _must_not_be_called(*args, **kwargs):
    raise AssertionError("the network must not be used")


def test_builds_the_database_when_missing(tmp_path, monkeypatch):
    calls = []

    def fake_world_bank(*args, **kwargs):
        calls.append("world_bank")
        return pd.DataFrame([("water_safe", 2020, 10.0)], columns=["key", "year", "value"])

    def fake_sdg(*args, **kwargs):
        calls.append("sdg")
        return pd.DataFrame(
            [("water_safe", 2020, 10.0, "ALLAREA", "G")],
            columns=["key", "year", "value", "dim_location", "dim_reporting_type"],
        )

    monkeypatch.setattr(bootstrap.worldbank, "fetch_all", fake_world_bank)
    monkeypatch.setattr(bootstrap.sdg, "fetch_all", fake_sdg)
    db = tmp_path / "built.db"
    assert bootstrap.ensure_dataset(db) is True
    assert len(storage.load_observations(db)) == 1
    assert calls == ["world_bank", "sdg"]


def test_does_nothing_when_the_database_exists(tmp_path, monkeypatch):
    db = tmp_path / "existing.db"
    db.write_bytes(b"")
    monkeypatch.setattr(bootstrap.worldbank, "fetch_all", _must_not_be_called)
    monkeypatch.setattr(bootstrap.sdg, "fetch_all", _must_not_be_called)
    assert bootstrap.ensure_dataset(db) is False
