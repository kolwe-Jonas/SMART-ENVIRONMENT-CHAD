"""Load the unified dataset from SQLite and run the consistency checks. Prints only."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from modules.analysis.quality import check_consistency  # noqa: E402
from modules.services import storage  # noqa: E402


def main() -> None:
    data = storage.load_observations()
    print(f"rows={len(data)} | indicators={data['indicator'].nunique()} | years={data['year'].min()}-{data['year'].max()}")
    problems = check_consistency(data)
    if problems:
        print(f"{len(problems)} problem(s) found:")
        for problem in problems:
            print(" -", problem)
    else:
        print("All consistency checks passed.")


if __name__ == "__main__":
    main()
