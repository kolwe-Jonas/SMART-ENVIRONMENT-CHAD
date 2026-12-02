"""Fetch the SDG series for Chad, print their shape and cross-check them with the World Bank. Discovery only."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from modules.services import sdg, worldbank  # noqa: E402

RAW_DIR = ROOT / "data" / "raw"


def cross_check(all_sdg: pd.DataFrame) -> None:
    """Compare the World Bank national series with the SDG API series (same JMP source)."""
    print("\n=== cross-check World Bank vs UN SDG API ===")
    try:
        wb = worldbank.fetch_all("TCD")
    except Exception as error:
        print(f"FAIL: {type(error).__name__}: {error}")
        return
    for key in ("water_safe", "sanitation_safe", "hygiene_basic"):
        rows = all_sdg[all_sdg["key"] == key]
        for column, wanted in (("dim_location", "ALLAREA"), ("dim_reporting_type", "G")):
            if column in rows.columns:
                rows = rows[rows[column] == wanted]
        merged = wb[wb["key"] == key][["year", "value"]].merge(
            rows[["year", "value"]], on="year", suffixes=("_wb", "_sdg")
        )
        if merged.empty:
            print(f"{key}: no common years")
            continue
        diff = (merged["value_wb"] - merged["value_sdg"]).abs()
        print(f"{key}: common years={len(merged)} max abs diff={diff.max():.4f} mean abs diff={diff.mean():.4f}")


def main() -> None:
    frames = []
    for key, code in sdg.SERIES.items():
        print(f"\n=== {key} ({code}) ===")
        try:
            frame = sdg.fetch_series(code)
        except Exception as error:
            print(f"FAIL: {type(error).__name__}: {error}")
            continue
        frame.insert(0, "key", key)
        frames.append(frame)
        print("rows:", len(frame), "| years:", frame["year"].min(), "-", frame["year"].max())
        print("columns:", list(frame.columns))
        dims = [c for c in frame.columns if c.startswith(("dim_", "attr_"))]
        if dims:
            print(frame.groupby(dims, dropna=False)["year"].agg(["count", "min", "max"]).to_string())
    if not frames:
        return
    all_sdg = pd.concat(frames, ignore_index=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    all_sdg.to_csv(RAW_DIR / "sdg_TCD.csv", index=False)
    cross_check(all_sdg)
    print("\nDone. CSV saved in data/raw/ (ignored by Git).")


if __name__ == "__main__":
    main()
