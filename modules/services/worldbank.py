"""World Bank Indicators API (v2) client. The WASH indicators below are sourced from WHO/UNICEF JMP."""
from __future__ import annotations

import pandas as pd
import requests

BASE_URL = "https://api.worldbank.org/v2"
INDICATORS: dict[str, str] = {
    "water_basic": "SH.H2O.BASW.ZS",
    "water_basic_urban": "SH.H2O.BASW.UR.ZS",
    "water_basic_rural": "SH.H2O.BASW.RU.ZS",
    "water_safe": "SH.H2O.SMDW.ZS",
    "sanitation_basic": "SH.STA.BASS.ZS",
    "sanitation_safe": "SH.STA.SMSS.ZS",
    "hygiene_basic": "SH.STA.HYGN.ZS",
    "hygiene_basic_urban": "SH.STA.HYGN.UR.ZS",
    "hygiene_basic_rural": "SH.STA.HYGN.RU.ZS",
}
COLUMNS = ["key", "country_iso3", "country", "indicator_code", "indicator", "year", "value"]


class WorldBankError(RuntimeError):
    """Raised when the World Bank API returns an error or an unexpected payload."""


def fetch_indicator(indicator_code: str, country: str = "TCD", timeout: int = 30) -> pd.DataFrame:
    """Return every yearly non-null value of one indicator for one country (long format)."""
    url = f"{BASE_URL}/country/{country}/indicator/{indicator_code}"
    rows: list[dict] = []
    page, pages = 1, 1
    while page <= pages:
        response = requests.get(
            url,
            params={"format": "json", "per_page": 1000, "page": page},
            timeout=timeout,
        )
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, list) or not payload:
            raise WorldBankError(f"Unexpected payload for {indicator_code}")
        if "message" in payload[0]:
            raise WorldBankError(f"API error for {indicator_code}: {payload[0]['message']}")
        pages = int(payload[0].get("pages", 1))
        for item in payload[1] or []:
            if item.get("value") is None:
                continue
            rows.append(
                {
                    "country_iso3": item.get("countryiso3code"),
                    "country": item["country"]["value"],
                    "indicator_code": item["indicator"]["id"],
                    "indicator": item["indicator"]["value"],
                    "year": int(item["date"]),
                    "value": float(item["value"]),
                }
            )
        page += 1
    frame = pd.DataFrame(rows, columns=COLUMNS[1:])
    return frame.sort_values("year").reset_index(drop=True)


def fetch_all(country: str = "TCD", timeout: int = 30) -> pd.DataFrame:
    """Fetch every indicator in INDICATORS for one country and stack them (long format)."""
    frames = []
    for key, code in INDICATORS.items():
        frame = fetch_indicator(code, country=country, timeout=timeout)
        frame.insert(0, "key", key)
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)[COLUMNS]
