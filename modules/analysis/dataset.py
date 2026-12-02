"""Build one unified WASH dataset (indicator, location, year, value) from the World Bank and UN SDG API frames."""
from __future__ import annotations

import pandas as pd

WB_SOURCE = "World Bank WDI (JMP)"
SDG_SOURCE = "UN SDG API (JMP)"
UNIT = "percent"
NATURE = "estimated"  # JMP values are modelled estimates (SDG attribute Nature = E)
KEY_COLUMNS = ["indicator", "location", "year"]
OUTPUT_COLUMNS = ["indicator", "location", "year", "value", "unit", "nature", "sources"]

# World Bank key (modules/services/worldbank.py) -> (indicator, location)
WB_MAP: dict[str, tuple[str, str]] = {
    "water_basic": ("water_basic", "national"),
    "water_basic_urban": ("water_basic", "urban"),
    "water_basic_rural": ("water_basic", "rural"),
    "water_safe": ("water_safe", "national"),
    "sanitation_basic": ("sanitation_basic", "national"),
    "sanitation_safe": ("sanitation_safe", "national"),
    "hygiene_basic": ("hygiene_basic", "national"),
    "hygiene_basic_urban": ("hygiene_basic", "urban"),
    "hygiene_basic_rural": ("hygiene_basic", "rural"),
}
# UN SDG API dimension "Location" -> location
SDG_LOCATIONS: dict[str, str] = {"ALLAREA": "national", "URBAN": "urban", "RURAL": "rural"}


class DatasetError(RuntimeError):
    """Raised when two sources disagree on the same indicator, location and year."""


def _from_world_bank(wb: pd.DataFrame) -> pd.DataFrame:
    frame = wb[wb["key"].isin(WB_MAP)].copy()
    pairs = [WB_MAP[key] for key in frame["key"]]
    frame["indicator"] = [pair[0] for pair in pairs]
    frame["location"] = [pair[1] for pair in pairs]
    frame["source"] = WB_SOURCE
    return frame[KEY_COLUMNS + ["value", "source"]]


def _from_sdg(sdg_frame: pd.DataFrame) -> pd.DataFrame:
    frame = sdg_frame[sdg_frame["dim_reporting_type"] == "G"]
    frame = frame[frame["dim_location"].isin(SDG_LOCATIONS)].copy()
    frame["indicator"] = frame["key"]
    frame["location"] = frame["dim_location"].map(SDG_LOCATIONS)
    frame["source"] = SDG_SOURCE
    return frame[KEY_COLUMNS + ["value", "source"]]


def build_dataset(wb: pd.DataFrame, sdg_frame: pd.DataFrame, tolerance: float = 1e-3) -> pd.DataFrame:
    """Merge both sources into one table. Values of the same observation that differ by at most
    `tolerance` percentage points (rounding noise) are merged, keeping the World Bank value;
    a larger difference raises DatasetError."""
    combined = pd.concat([_from_world_bank(wb), _from_sdg(sdg_frame)], ignore_index=True)
    grouped = combined.groupby(KEY_COLUMNS, as_index=False).agg(
        value=("value", "first"),
        spread=("value", lambda s: float(s.max() - s.min())),
        sources=("source", lambda s: "; ".join(sorted(set(s)))),
    )
    conflicts = grouped[grouped["spread"] > tolerance]
    if not conflicts.empty:
        raise DatasetError(f"Sources disagree on {len(conflicts)} observation(s):\n{conflicts.to_string()}")
    grouped["unit"] = UNIT
    grouped["nature"] = NATURE
    return grouped[OUTPUT_COLUMNS].sort_values(KEY_COLUMNS).reset_index(drop=True)
