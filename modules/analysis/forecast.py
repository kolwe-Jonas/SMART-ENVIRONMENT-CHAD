"""Linear-trend projection of WASH series with prediction intervals (stdlib, numpy and pandas only)."""
from __future__ import annotations

from dataclasses import dataclass
from statistics import NormalDist

import numpy as np
import pandas as pd

MIN_POINTS = 8
DEFAULT_WINDOW = 12
SCENARIO_WINDOWS: tuple[int, ...] = (8, 12, 16)


class ForecastError(ValueError):
    """Raised when a series cannot be projected (too few points, bad horizon)."""


@dataclass(frozen=True)
class TrendForecast:
    """Result of a linear-trend projection."""

    frame: pd.DataFrame  # columns: year, fitted, lower, upper, is_projection
    slope: float  # percentage points per year
    r_squared: float
    n_points: int
    window_start: int
    window_end: int


def t_quantile(p: float, df: int) -> float:
    """Student t quantile via a Cornish-Fisher expansion of the normal quantile (accurate to ~1e-3 for df >= 6)."""
    z = NormalDist().inv_cdf(p)
    return (
        z
        + (z**3 + z) / (4 * df)
        + (5 * z**5 + 16 * z**3 + 3 * z) / (96 * df**2)
        + (3 * z**7 + 19 * z**5 + 17 * z**3 - 15 * z) / (384 * df**3)
    )


def forecast_trend(
    series: pd.DataFrame,
    horizon_year: int,
    window: int = DEFAULT_WINDOW,
    level: float = 0.95,
    clip: tuple[float, float] = (0.0, 100.0),
) -> TrendForecast:
    """Fit an OLS line on the last `window` points of `series` (columns year, value) and project it.

    The prediction interval only reflects the fit of the line: JMP values are already smoothed by a model,
    so the interval understates the real uncertainty.
    """
    data = series[["year", "value"]].dropna().sort_values("year").drop_duplicates("year")
    last_year = int(data["year"].max())
    if horizon_year <= last_year:
        raise ForecastError("horizon_year must be after the last observed year")
    window_data = data.tail(window)
    n = len(window_data)
    if n < MIN_POINTS:
        raise ForecastError(f"at least {MIN_POINTS} points are required, got {n}")
    x = window_data["year"].to_numpy(dtype=float)
    y = window_data["value"].to_numpy(dtype=float)
    x_mean = x.mean()
    sxx = float(((x - x_mean) ** 2).sum())
    slope = float(((x - x_mean) * (y - y.mean())).sum() / sxx)
    intercept = float(y.mean() - slope * x_mean)
    residuals = y - (intercept + slope * x)
    df = n - 2
    sum_sq = float((residuals**2).sum())
    sigma = float(np.sqrt(sum_sq / df))
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r_squared = 1.0 - sum_sq / ss_tot if ss_tot > 0 else 1.0
    quantile = t_quantile(0.5 + level / 2, df)
    grid = np.arange(int(x.min()), horizon_year + 1, dtype=float)
    centre = intercept + slope * grid
    margin = quantile * sigma * np.sqrt(1 + 1 / n + (grid - x_mean) ** 2 / sxx)
    low, high = clip
    frame = pd.DataFrame(
        {
            "year": grid.astype(int),
            "fitted": np.clip(centre, low, high),
            "lower": np.clip(centre - margin, low, high),
            "upper": np.clip(centre + margin, low, high),
            "is_projection": grid > last_year,
        }
    )
    return TrendForecast(frame, slope, r_squared, n, int(x.min()), last_year)


def scenario_range(
    series: pd.DataFrame, horizon_year: int, windows: tuple[int, ...] = SCENARIO_WINDOWS
) -> pd.DataFrame:
    """Value projected at horizon_year by linear trends fitted on different windows (columns window, value, slope)."""
    rows = []
    for window in windows:
        result = forecast_trend(series, horizon_year, window=window)
        rows.append({"window": window, "value": float(result.frame.iloc[-1]["fitted"]), "slope": result.slope})
    return pd.DataFrame(rows)
