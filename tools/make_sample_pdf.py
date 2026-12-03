"""Generate sample PDF reports from FICTIONAL data into data/samples/ (ignored by Git) to check the layout by eye."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from modules.analysis import importer  # noqa: E402
from modules.reports import pdf  # noqa: E402

OUT_DIR = ROOT / "data" / "samples"


def main() -> None:
    years = list(range(2015, 2025))
    rows: dict[str, list] = {"region": [], "year": [], "water access": [], "sanitation access": []}
    for region, base in (("North & East <test>", 30.0), ("South", 55.0), ("الشمال", 45.0)):
        for index, year in enumerate(years):
            rows["region"].append(region)
            rows["year"].append(year)
            rows["water access"].append(base + 1.5 * index)
            rows["sanitation access"].append(base / 2 + 0.8 * index)
    result = importer.clean_table(
        pd.DataFrame(rows), "year", ["water access", "sanitation access"], "region", percent=True
    )
    summary = importer.summarize(result.data)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for lang in pdf.PDF_LANGUAGES:
        content = pdf.build_import_report(lang, "sample file.csv", result.data, result.report, summary, percent=True)
        path = OUT_DIR / f"sample_report_{lang}.pdf"
        path.write_bytes(content)
        print(f"{path} ({len(content)} bytes)")


if __name__ == "__main__":
    main()
