"""Tests for the consistency checks (fictional values)."""
import pandas as pd

from modules.analysis import quality


def _frame(rows):
    return pd.DataFrame(rows, columns=["indicator", "location", "year", "value"])


CLEAN = [
    ("water_basic", "national", 2020, 50.0),
    ("water_basic", "urban", 2020, 70.0),
    ("water_basic", "rural", 2020, 40.0),
    ("water_safe", "national", 2020, 10.0),
]


def test_clean_data_has_no_problem():
    assert quality.check_consistency(_frame(CLEAN)) == []


def test_out_of_range_is_reported():
    rows = CLEAN + [("hygiene_basic", "national", 2020, 101.0)]
    assert any("out of" in p for p in quality.check_consistency(_frame(rows)))


def test_national_outside_urban_rural_is_reported():
    rows = [
        ("water_basic", "national", 2020, 90.0),
        ("water_basic", "urban", 2020, 70.0),
        ("water_basic", "rural", 2020, 40.0),
    ]
    assert any("national outside" in p for p in quality.check_consistency(_frame(rows)))


def test_safe_above_basic_is_reported():
    rows = CLEAN + [("water_safe", "urban", 2020, 80.0)]
    assert any("exceeds" in p for p in quality.check_consistency(_frame(rows)))
