"""Tests for the latest-value helper (fictional values)."""
import pandas as pd
import pytest

from modules.analysis.indicators import latest_value


def _data():
    return pd.DataFrame(
        [
            ("water_basic", "national", 2000, 40.0),
            ("water_basic", "national", 2024, 52.0),
            ("water_basic", "urban", 2024, 70.0),
        ],
        columns=["indicator", "location", "year", "value"],
    )


def test_latest_value_returns_first_and_last_points():
    result = latest_value(_data(), "water_basic")
    assert (result.year, result.value, result.first_year, result.first_value) == (2024, 52.0, 2000, 40.0)
    assert result.delta == pytest.approx(12.0)


def test_latest_value_respects_the_location():
    assert latest_value(_data(), "water_basic", "urban").value == 70.0


def test_missing_series_returns_none():
    assert latest_value(_data(), "hygiene_basic") is None
