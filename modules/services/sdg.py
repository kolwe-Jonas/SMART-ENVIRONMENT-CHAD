"""UN SDG API (UNSD) client. SDG 6.1.1 and 6.2.1 series come from WHO/UNICEF JMP estimates."""
from __future__ import annotations

import pandas as pd
import requests

BASE_URL = "https://unstats.un.org/SDGAPI/v1/sdg"
CHAD_AREA_CODE = "148"  # M49 code of Chad, found by tools/check_apis.py
SERIES: dict[str, str] = {
    "water_safe": "SH_H2O_SAFE",
    "sanitation_safe": "SH_SAN_SAFE",
    "hygiene_basic": "SH_SAN_HNDWSH",
    "open_defecation": "SH_SAN_DEFECT",
}
PAGE_SIZE = 1000
BASE_COLUMNS = ["series", "series_description", "area_code", "area", "year", "value", "source"]


class SdgApiError(RuntimeError):
    """Raised when the SDG API returns an unexpected payload or needs pagination."""


def _slug(name: str) -> str:
    return name.strip().lower().replace(" ", "_")


def find_area_code(name: str = "Chad", timeout: int = 60) -> str:
    """Return the M49 code of a geographic area found by exact (case-insensitive) name."""
    response = requests.get(f"{BASE_URL}/GeoArea/List", timeout=timeout)
    response.raise_for_status()
    for area in response.json():
        if str(area.get("geoAreaName", "")).strip().lower() == name.lower():
            return str(area["geoAreaCode"])
    raise SdgApiError(f"Area not found: {name}")


def fetch_series(series_code: str, area_code: str = CHAD_AREA_CODE, timeout: int = 60) -> pd.DataFrame:
    """Return every non-null observation of one series for one area (long format)."""
    response = requests.get(
        f"{BASE_URL}/Series/Data",
        params={"seriesCode": series_code, "areaCode": area_code, "pageSize": PAGE_SIZE},
        timeout=timeout,
    )
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict) or "data" not in payload:
        raise SdgApiError(f"Unexpected payload for {series_code}")
    if int(payload.get("totalPages", 1)) > 1:
        raise SdgApiError(f"{series_code}: pagination needed (totalPages={payload['totalPages']})")
    rows: list[dict] = []
    for obs in payload["data"]:
        if obs.get("value") in (None, ""):
            continue
        row = {
            "series": obs["series"],
            "series_description": obs.get("seriesDescription"),
            "area_code": str(obs.get("geoAreaCode")),
            "area": obs.get("geoAreaName"),
            "year": int(float(obs["timePeriodStart"])),
            "value": float(obs["value"]),
            "source": obs.get("source"),
        }
        for key, val in (obs.get("dimensions") or {}).items():
            row[f"dim_{_slug(key)}"] = val
        for key, val in (obs.get("attributes") or {}).items():
            row[f"attr_{_slug(key)}"] = val
        rows.append(row)
    if not rows:
        return pd.DataFrame(columns=BASE_COLUMNS)
    return pd.DataFrame(rows).sort_values("year").reset_index(drop=True)


def fetch_all(area_code: str = CHAD_AREA_CODE, timeout: int = 60) -> pd.DataFrame:
    """Fetch every series in SERIES for one area and stack them (long format)."""
    frames = []
    for key, code in SERIES.items():
        frame = fetch_series(code, area_code=area_code, timeout=timeout)
        frame.insert(0, "key", key)
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)
