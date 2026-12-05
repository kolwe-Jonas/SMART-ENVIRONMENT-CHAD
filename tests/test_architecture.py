"""Tests for the deterministic import graph and architecture inventory."""
from pathlib import Path

from tools.make_architecture_diagram import (
    build_import_graph,
    find_cycles,
    generate_architecture,
)

ROOT = Path(__file__).resolve().parents[1]


def test_architecture_mentions_all_modules_and_is_deterministic(tmp_path: Path) -> None:
    first = generate_architecture(ROOT, tmp_path / "first.md")
    second = generate_architecture(ROOT, tmp_path / "second.md")

    assert first == second
    missing = [
        path.relative_to(ROOT).as_posix()
        for path in sorted((ROOT / "modules").rglob("*.py"))
        if path.relative_to(ROOT).as_posix() not in first
    ]
    assert not missing, f"Modules missing from architecture document: {missing}"


def test_modules_have_no_import_cycles() -> None:
    cycles = find_cycles(build_import_graph(ROOT))
    assert not cycles, f"Import cycles: {cycles}"
