"""Fetch World Bank and UN SDG data for Chad, build the unified dataset and store it in SQLite."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from modules.analysis.dataset import build_dataset  # noqa: E402
from modules.analysis import bootstrap  # noqa: E402
from modules.services import sdg, storage, worldbank  # noqa: E402


def main() -> None:
    wb = worldbank.fetch_all("TCD")
    sdg_frame = sdg.fetch_all()
    data = build_dataset(wb, sdg_frame)
    storage.save_observations(data)
    if "--snapshot" in sys.argv:
        bootstrap.write_snapshot(data)
        print(f"snapshot written to {bootstrap.SNAPSHOT_DIR}")
    csv_path = storage.DEFAULT_DB_PATH.parent / "wash_chad.csv"
    data.to_csv(csv_path, index=False)
    print(f"rows={len(data)} | db={storage.DEFAULT_DB_PATH} | csv={csv_path}")
    summary = data.groupby(["indicator", "location"])["year"].agg(["count", "min", "max"])
    print(summary.to_string())
    latest = data.loc[data.groupby(["indicator", "location"])["year"].idxmax()]
    print("\nLatest year per series:")
    print(latest[["indicator", "location", "year", "value"]].to_string(index=False))


if __name__ == "__main__":
    main()
