"""Offline tests for the unified dataset builder (frames are synthetic test fixtures)."""
import pandas as pd
import pytest

from modules.analysis import dataset


def _wb(rows):
    return pd.DataFrame(rows, columns=["key", "year", "value"])


def _sdg(rows):
    return pd.DataFrame(rows, columns=["key", "year", "value", "dim_location", "dim_reporting_type"])


def test_overlapping_values_are_merged_with_both_sources():
    wb = _wb([("water_safe", 2020, 10.0)])
    sdg = _sdg([("water_safe", 2020, 10.0, "ALLAREA", "G")])
    result = dataset.build_dataset(wb, sdg)
    assert len(result) == 1
    row = result.iloc[0]
    assert (row["indicator"], row["location"], row["year"], row["value"]) == ("water_safe", "national", 2020, 10.0)
    assert dataset.WB_SOURCE in row["sources"] and dataset.SDG_SOURCE in row["sources"]


def test_source_only_rows_are_kept_and_locations_mapped():
    wb = _wb([("water_basic", 2020, 40.0)])
    sdg = _sdg([("open_defecation", 2020, 30.0, "URBAN", "G")])
    result = dataset.build_dataset(wb, sdg)
    keys = set(zip(result["indicator"], result["location"]))
    assert keys == {("water_basic", "national"), ("open_defecation", "urban")}


def test_conflicting_values_raise():
    wb = _wb([("water_safe", 2020, 10.0)])
    sdg = _sdg([("water_safe", 2020, 12.0, "ALLAREA", "G")])
    with pytest.raises(dataset.DatasetError):
        dataset.build_dataset(wb, sdg)


def test_non_global_reporting_types_are_ignored():
    wb = _wb([("water_basic", 2020, 40.0)])
    sdg = _sdg([("water_safe", 2020, 5.0, "ALLAREA", "N")])
    result = dataset.build_dataset(wb, sdg)
    assert set(result["indicator"]) == {"water_basic"}


def test_rounding_noise_below_tolerance_is_merged():
    wb = _wb([("hygiene_basic_urban", 2020, 34.5)])
    sdg = _sdg([("hygiene_basic", 2020, 34.500002, "URBAN", "G")])
    result = dataset.build_dataset(wb, sdg)
    assert len(result) == 1
    row = result.iloc[0]
    assert (row["indicator"], row["location"], row["year"]) == ("hygiene_basic", "urban", 2020)
    assert row["value"] == 34.5
