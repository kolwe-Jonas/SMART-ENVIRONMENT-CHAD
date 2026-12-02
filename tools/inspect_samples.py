"""Print the real structure of the raw API samples saved by check_apis.py. Discovery only."""
from __future__ import annotations

import json
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"


def load(name: str):
    return json.loads((RAW / f"sample_{name}.json").read_text(encoding="utf-8"))


def show(label: str, obj, limit: int = 3000) -> None:
    text = json.dumps(obj, ensure_ascii=False, indent=2)
    suffix = " ...[truncated]" if len(text) > limit else ""
    print(f"\n--- {label} ---\n{text[:limit]}{suffix}")


def main() -> None:
    try:
        data = load("sdg_data_SH_H2O_SAFE")
        show("SDG data: page info", {k: data[k] for k in ("size", "totalElements", "totalPages", "pageNumber")})
        show("SDG data: attributes", data["attributes"])
        show("SDG data: dimensions", data["dimensions"])
        show("SDG data: first 2 observations", data["data"][:2])
        for name in ("sdg_series_list_6.1.1", "sdg_series_list_6.2.1"):
            show(name, load(name))
        sdg6 = load("sdg6data_6_1_1")
        show("sdg6data: element 0", sdg6[0])
        if len(sdg6) > 1:
            second = sdg6[1]
            show(f"sdg6data: element 1 (type={type(second).__name__})", second[:2] if isinstance(second, list) else second)
    except (json.JSONDecodeError, KeyError, FileNotFoundError) as error:
        print(f"FAIL: {type(error).__name__}: {error}")


if __name__ == "__main__":
    main()
