"""Small helpers to read the latest figure of one series from the unified dataset."""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class LatestValue:
    """Latest value of a series, with its first value for the change since the start."""

    value: float
    year: int
    first_value: float
    first_year: int

    @property
    def delta(self) -> float:
        """Change since the first year, in percentage points."""
        return self.value - self.first_value


def latest_value(data: pd.DataFrame, indicator: str, location: str = "national") -> LatestValue | None:
    """Return the latest value of one series, or None when the series is missing."""
    series = data[(data["indicator"] == indicator) & (data["location"] == location)].sort_values("year")
    if series.empty:
        return None
    first, last = series.iloc[0], series.iloc[-1]
    return LatestValue(float(last["value"]), int(last["year"]), float(first["value"]), int(first["year"]))
