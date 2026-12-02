"""Consistency checks on the unified WASH dataset (pure functions, no I/O)."""
from __future__ import annotations

import pandas as pd


def check_consistency(data: pd.DataFrame, tolerance: float = 1e-3) -> list[str]:
    """Return human-readable problems found; an empty list means every check passes."""
    problems: list[str] = []

    out_of_range = data[(data["value"] < -tolerance) | (data["value"] > 100 + tolerance)]
    for row in out_of_range.itertuples():
        problems.append(f"value out of [0, 100]: {row.indicator}/{row.location}/{row.year} = {row.value}")

    wide = data.pivot_table(index=["indicator", "year"], columns="location", values="value", aggfunc="first")
    if {"national", "urban", "rural"} <= set(wide.columns):
        complete = wide.dropna(subset=["national", "urban", "rural"])
        low = complete[["urban", "rural"]].min(axis=1)
        high = complete[["urban", "rural"]].max(axis=1)
        outside = complete[(complete["national"] < low - tolerance) | (complete["national"] > high + tolerance)]
        for indicator, year in outside.index:
            problems.append(f"national outside urban/rural range: {indicator}/{year}")

    for safe, basic in (("water_safe", "water_basic"), ("sanitation_safe", "sanitation_basic")):
        safe_rows = data[data["indicator"] == safe][["location", "year", "value"]]
        basic_rows = data[data["indicator"] == basic][["location", "year", "value"]]
        merged = safe_rows.merge(basic_rows, on=["location", "year"], suffixes=("_safe", "_basic"))
        too_high = merged[merged["value_safe"] > merged["value_basic"] + tolerance]
        for row in too_high.itertuples():
            problems.append(f"{safe} exceeds {basic}: {row.location}/{row.year}")

    return problems
