"""Catalog of themes and indicators shown in the app."""
from __future__ import annotations

THEMES: dict[str, list[str]] = {
    "water": ["water_basic", "water_safe"],
    "sanitation": ["sanitation_basic", "sanitation_safe", "open_defecation"],
    "hygiene": ["hygiene_basic"],
}
LOCATIONS: list[str] = ["national", "urban", "rural"]
HORIZON_YEAR = 2030  # SDG target year, horizon of the trend projection
# Reference values for the gap shown in the app (universal access; end of open defecation). Not forecasts.
TARGETS: dict[str, float] = {
    "water_basic": 100.0,
    "water_safe": 100.0,
    "sanitation_basic": 100.0,
    "sanitation_safe": 100.0,
    "hygiene_basic": 100.0,
    "open_defecation": 0.0,
}
HOME_INDICATORS: list[str] = ["water_basic", "sanitation_basic", "hygiene_basic", "open_defecation"]
