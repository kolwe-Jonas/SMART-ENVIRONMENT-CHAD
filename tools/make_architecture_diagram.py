"""Generate a deterministic project import graph and module inventory."""
from __future__ import annotations

import argparse
import ast
import re
from pathlib import Path

SOURCE_PATTERNS = ("app.py", "pages/*.py", "modules/**/*.py", "config/*.py")


def collect_sources(root: Path) -> list[Path]:
    """Return all architecture source files in stable path order."""
    return sorted(
        {path for pattern in SOURCE_PATTERNS for path in root.glob(pattern) if path.is_file()},
        key=lambda path: path.relative_to(root).as_posix(),
    )


def module_name(root: Path, path: Path) -> str:
    """Convert a project source path to its import-style module name."""
    parts = list(path.relative_to(root).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def _known_import(name: str, known_modules: set[str]) -> str | None:
    """Resolve an import to the longest matching project module."""
    candidates = [".".join(name.split(".")[:length]) for length in range(len(name.split(".")), 0, -1)]
    return next((candidate for candidate in candidates if candidate in known_modules), None)


def _absolute_from_module(current: str, is_package: bool, level: int, imported: str | None) -> str:
    """Resolve an absolute or relative ImportFrom module name."""
    if not level:
        return imported or ""
    package_parts = current.split(".")
    if not is_package:
        package_parts.pop()
    package_parts = package_parts[: max(0, len(package_parts) - level + 1)]
    if imported:
        package_parts.extend(imported.split("."))
    return ".".join(package_parts)


def build_import_graph(root: Path) -> dict[str, set[str]]:
    """Build project-only import edges using Python's AST."""
    sources = collect_sources(root)
    path_by_module = {module_name(root, path): path for path in sources}
    known_modules = set(path_by_module)
    graph = {name: set() for name in known_modules}

    for current, path in path_by_module.items():
        is_package = path.name == "__init__.py"
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported = _known_import(alias.name, known_modules)
                    if imported:
                        graph[current].add(imported)
            elif isinstance(node, ast.ImportFrom):
                base = _absolute_from_module(current, is_package, node.level, node.module)
                imported_modules = {
                    target
                    for alias in node.names
                    if (target := _known_import(f"{base}.{alias.name}".strip("."), known_modules))
                }
                if imported_modules:
                    graph[current].update(imported_modules)
                else:
                    imported = _known_import(base, known_modules)
                    if imported:
                        graph[current].add(imported)
    return graph


def find_cycles(graph: dict[str, set[str]]) -> list[tuple[str, ...]]:
    """Return each simple directed import cycle once, restricted to modules/."""
    modules = {name for name in graph if name == "modules" or name.startswith("modules.")}
    adjacency = {name: graph[name] & modules for name in modules}
    cycles: set[tuple[str, ...]] = set()

    for start in sorted(modules):
        path = [start]
        visited = {start}

        def walk(current: str) -> None:
            for neighbor in sorted(adjacency[current]):
                if neighbor == start:
                    cycles.add(tuple(path + [start]))
                elif neighbor >= start and neighbor not in visited:
                    visited.add(neighbor)
                    path.append(neighbor)
                    walk(neighbor)
                    path.pop()
                    visited.remove(neighbor)

        walk(start)
    return sorted(cycles)


def _group_for(root: Path, path: Path) -> str:
    """Return the Mermaid subgraph label for a source file."""
    parts = path.relative_to(root).parts
    if parts[0] == "app.py":
        return "root"
    if parts[0] == "modules":
        return "modules" if len(parts) == 1 or parts[1] == "__init__.py" else f"modules/{parts[1]}"
    return parts[0]


def render_architecture(root: Path) -> str:
    """Render the project import graph, docstrings and cycle inventory."""
    sources = collect_sources(root)
    graph = build_import_graph(root)
    path_by_module = {module_name(root, path): path for path in sources}
    node_ids = {
        name: "n_" + re.sub(r"[^A-Za-z0-9_]", "_", path.relative_to(root).as_posix())
        for name, path in path_by_module.items()
    }

    lines = ["# Architecture", "", "## Import graph", "", "```mermaid", "flowchart LR"]
    groups: dict[str, list[str]] = {}
    for name, path in path_by_module.items():
        groups.setdefault(_group_for(root, path), []).append(name)

    for group in sorted(groups):
        group_id = "g_" + re.sub(r"[^A-Za-z0-9_]", "_", group)
        lines.append(f'    subgraph {group_id}["{group}"]')
        for name in sorted(groups[group], key=lambda item: path_by_module[item].relative_to(root).as_posix()):
            label = path_by_module[name].relative_to(root).as_posix()
            lines.append(f'        {node_ids[name]}["{label}"]')
        lines.append("    end")

    for source in sorted(graph):
        for target in sorted(graph[source]):
            lines.append(f"    {node_ids[source]} --> {node_ids[target]}")

    lines.extend(["```", "", "## Modules and first docstring line", "", "| Module | First docstring line |", "|---|---|"])
    for name in sorted(path_by_module):
        path = path_by_module[name]
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        docstring = ast.get_docstring(tree) or ""
        first_line = next((line.strip() for line in docstring.splitlines() if line.strip()), "(none)")
        first_line = first_line.replace("|", r"\|")
        lines.append(f"| `{path.relative_to(root).as_posix()}` | {first_line} |")

    cycles = find_cycles(graph)
    lines.extend(["", "## Import cycles", ""])
    lines.extend(
        [f"- `{ ' -> '.join(cycle) }`" for cycle in cycles] if cycles else ["None."]
    )
    return "\n".join(lines) + "\n"


def generate_architecture(root: Path, output_path: Path) -> str:
    """Write the deterministic architecture document and return its text."""
    text = render_architecture(root)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(text, encoding="utf-8", newline="\n")
    return text


def main() -> None:
    """Generate docs/ARCHITECTURE.md for the current project."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output_path = args.output or args.root / "docs" / "ARCHITECTURE.md"
    generate_architecture(args.root, output_path)
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
