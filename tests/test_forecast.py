"""Tests for the linear-trend projection (fictional series)."""
import pandas as pd
import pytest

from modules.analysis import forecast


def _series(start, end, func):
    years = list(range(start, end + 1))
    return pd.DataFrame({"year": years, "value": [func(y) for y in years]})


def test_t_quantile_matches_reference_values():
    assert forecast.t_quantile(0.975, 8) == pytest.approx(2.306, abs=0.01)
    assert forecast.t_quantile(0.975, 10) == pytest.approx(2.228, abs=0.01)
    assert forecast.t_quantile(0.975, 20) == pytest.approx(2.086, abs=0.01)
    assert forecast.t_quantile(0.5, 10) == pytest.approx(0.0, abs=1e-9)


def test_perfect_line_is_recovered():
    series = _series(2010, 2024, lambda y: 10 + 2 * (y - 2010))
    result = forecast.forecast_trend(series, 2030, window=12)
    last = result.frame.iloc[-1]
    assert result.slope == pytest.approx(2.0)
    assert result.r_squared == pytest.approx(1.0)
    assert last["year"] == 2030 and bool(last["is_projection"])
    assert last["fitted"] == pytest.approx(50.0)
    assert abs(last["upper"] - last["lower"]) < 1e-6


def test_interval_widens_with_horizon_and_contains_fit():
    series = _series(2010, 2024, lambda y: 20 + 1.5 * (y - 2010) + (0.5 if y % 2 == 0 else -0.5))
    frame = forecast.forecast_trend(series, 2030, window=12).frame
    width = frame["upper"] - frame["lower"]
    assert width.iloc[-1] > width[frame["year"] == 2024].iloc[0] > 0
    assert (frame["lower"] <= frame["fitted"]).all()
    assert (frame["fitted"] <= frame["upper"]).all()


def test_projection_is_clipped_to_0_100():
    series = _series(2010, 2024, lambda y: 50 + 3 * (y - 2010))
    frame = forecast.forecast_trend(series, 2030, window=12).frame
    assert frame["upper"].max() <= 100.0
    assert frame.iloc[-1]["fitted"] == pytest.approx(100.0)


def test_too_few_points_raises():
    series = _series(2020, 2024, lambda y: float(y - 2000))
    with pytest.raises(forecast.ForecastError):
        forecast.forecast_trend(series, 2030)


def test_horizon_must_be_after_last_year():
    series = _series(2010, 2024, lambda y: float(y - 2000))
    with pytest.raises(forecast.ForecastError):
        forecast.forecast_trend(series, 2024)


def test_scenario_range_has_one_row_per_window():
    series = _series(2000, 2024, lambda y: 10 + 0.5 * (y - 2000))
    result = forecast.scenario_range(series, 2030)
    assert list(result["window"]) == list(forecast.SCENARIO_WINDOWS)
    assert set(result.columns) == {"window", "value", "slope"}
