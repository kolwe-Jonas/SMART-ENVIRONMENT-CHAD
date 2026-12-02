"""Probe the data sources and print the real response structure. Discovery only."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from modules.services import worldbank  # noqa: E402

RAW_DIR = ROOT / "data" / "raw"
SDG_BASE = "https://unstats.un.org/SDGAPI/v1/sdg"
SDG6_BASE = "https://sdg6data.org/api/indicator"


def describe(obj, depth: int = 0) -> str:
    """Short description of the structure of a JSON object."""
    if isinstance(obj, dict):
        return "dict keys=" + str(list(obj.keys())[:15])
    if isinstance(obj, list):
        inner = describe(obj[0], depth + 1) if obj else "empty"
        return f"list len={len(obj)} first={inner}"
    return type(obj).__name__


def probe(name: str, url: str, params: dict | None = None):
    """GET a URL, print status and structure, save a raw sample, return parsed JSON or None."""
    print(f"\n=== {name} ===\n{url} params={params}")
    try:
        response = requests.get(url, params=params, timeout=60)
        print(f"status={response.status_code} content-type={response.headers.get('content-type')}")
        data = response.json()
    except Exception as error:  # discovery script: report everything
        print(f"FAIL: {type(error).__name__}: {error}")
        return None
    print("structure:", describe(data))
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    (RAW_DIR / f"sample_{name}.json").write_text(
        json.dumps(data, ensure_ascii=False)[:300_000], encoding="utf-8"
    )
    return data


def check_world_bank() -> None:
    print("\n=== world_bank (client) ===")
    try:
        frame = worldbank.fetch_all("TCD")
    except Exception as error:
        print(f"FAIL: {type(error).__name__}: {error}")
        return
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    frame.to_csv(RAW_DIR / "worldbank_TCD.csv", index=False)
    summary = frame.groupby("key")["year"].agg(["count", "min", "max"])
    print(summary.to_string())


def check_un_sdg() -> None:
    areas = probe("sdg_geoarea_list", f"{SDG_BASE}/GeoArea/List")
    area_code = None
    if isinstance(areas, list):
        for area in areas:
            if str(area.get("geoAreaName", "")).strip().lower() == "chad":
                area_code = area.get("geoAreaCode")
    print("chad areaCode:", area_code)
    for indicator in ("6.1.1", "6.2.1"):
        probe(f"sdg_series_list_{indicator}", f"{SDG_BASE}/Indicator/{indicator}/Series/List")
    if area_code is not None:
        probe(
            "sdg_data_SH_H2O_SAFE",
            f"{SDG_BASE}/Series/Data",
            {"seriesCode": "SH_H2O_SAFE", "areaCode": area_code, "pageSize": 50},
        )


def check_sdg6_portal() -> None:
    probe("sdg6data_6_1_1", f"{SDG6_BASE}/6.1.1", {"_format": "json", "country": "TCD"})


if __name__ == "__main__":
    check_world_bank()
    check_un_sdg()
    check_sdg6_portal()
    print("\nDone. Raw samples are in data/raw/ (ignored by Git).")
