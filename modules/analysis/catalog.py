"""Catalog of themes and indicators shown in the app."""
from __future__ import annotations

THEMES: dict[str, list[str]] = {
    "water": ["water_basic", "water_safe"],
    "sanitation": ["sanitation_basic", "sanitation_safe", "open_defecation"],
    "hygiene": ["hygiene_basic"],
}
LOCATIONS: list[str] = ["national", "urban", "rural"]
