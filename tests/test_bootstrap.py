"""Offline tests for ensure_dataset (the network is mocked; values are fictional)."""
import json
from datetime import date

import pandas as pd
import pytest
import requests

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


def _snapshot_frame() -> pd.DataFrame:
    return pd.DataFrame(
        [("water_safe", "national", 2020, 10.0, "percent", "estimated", "World Bank WDI (JMP); UN SDG API (JMP)")],
        columns=["indicator", "location", "year", "value", "unit", "nature", "sources"],
    )


def _offline(*args, **kwargs):
    raise requests.ConnectionError("offline")


def test_snapshot_metadata_lists_date_rows_and_sources(tmp_path):
    bootstrap.write_snapshot(_snapshot_frame(), generated_on=date(2026, 12, 4), directory=tmp_path)
    meta = json.loads((tmp_path / bootstrap.SNAPSHOT_META_FILE).read_text(encoding="utf-8"))
    assert meta == {"generated_on": "2026-12-04", "rows": 1, "sources": ["UN SDG API (JMP)", "World Bank WDI (JMP)"]}


def test_falls_back_to_the_snapshot_when_the_sources_fail(tmp_path, monkeypatch):
    directory = tmp_path / "snapshot"
    bootstrap.write_snapshot(_snapshot_frame(), generated_on=date(2026, 12, 4), directory=directory)
    monkeypatch.setattr(bootstrap.worldbank, "fetch_all", _offline)
    db = tmp_path / "fallback.db"
    assert bootstrap.ensure_dataset_or_snapshot(db, directory) == "snapshot"
    assert len(storage.load_observations(db)) == 1
    assert bootstrap.snapshot_in_use(db) == "2026-12-04"


def test_the_error_is_raised_when_no_snapshot_exists(tmp_path, monkeypatch):
    monkeypatch.setattr(bootstrap.worldbank, "fetch_all", _offline)
    with pytest.raises(requests.ConnectionError):
        bootstrap.ensure_dataset_or_snapshot(tmp_path / "x.db", tmp_path / "missing")


def test_a_successful_build_reports_built_then_existing(tmp_path, monkeypatch):
    monkeypatch.setattr(
        bootstrap.worldbank,
        "fetch_all",
        lambda *a, **k: pd.DataFrame([("water_safe", 2020, 10.0)], columns=["key", "year", "value"]),
    )
    monkeypatch.setattr(
        bootstrap.sdg,
        "fetch_all",
        lambda *a, **k: pd.DataFrame(
            [("water_safe", 2020, 10.0, "ALLAREA", "G")],
            columns=["key", "year", "value", "dim_location", "dim_reporting_type"],
        ),
    )
    db = tmp_path / "built.db"
    assert bootstrap.ensure_dataset_or_snapshot(db, tmp_path / "none") == "built"
    assert bootstrap.snapshot_in_use(db) is None
    assert bootstrap.ensure_dataset_or_snapshot(db, tmp_path / "none") == "existing"
