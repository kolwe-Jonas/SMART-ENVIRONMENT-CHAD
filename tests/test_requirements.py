"""Every third-party package imported by the app must be declared in requirements.txt (deployment safety)."""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECT_PACKAGES = {"config", "modules"}
IMPORT_TO_PACKAGE = {"PIL": "pillow", "yaml": "pyyaml", "sklearn": "scikit-learn"}
APP_PATHS = [ROOT / "app.py", *ROOT.glob("pages/*.py"), *ROOT.glob("modules/**/*.py"), *ROOT.glob("config/*.py")]
# Used indirectly: Excel engine of pandas, XML protection of openpyxl, st.login.
INDIRECT = {"openpyxl", "defusedxml", "authlib"}


def _requirement_names() -> set[str]:
    names: set[str] = set()
    for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines():
        line = line.split("#")[0].strip()
        if line:
            names.add(re.split(r"[<>=!~\[; ]", line, maxsplit=1)[0].lower().replace("_", "-"))
    return names


def _imported_top_level_modules() -> set[str]:
    found: set[str] = set()
    for path in APP_PATHS:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                found.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                found.add(node.module.split(".")[0])
    return found


def test_third_party_imports_are_declared_in_requirements():
    declared = _requirement_names()
    third_party = {
        name
        for name in _imported_top_level_modules()
        if name not in sys.stdlib_module_names and name not in PROJECT_PACKAGES
    }
    needed = {IMPORT_TO_PACKAGE.get(name, name).lower().replace("_", "-") for name in third_party}
    assert not (needed - declared), f"Missing from requirements.txt: {sorted(needed - declared)}"


def test_indirect_dependencies_are_declared():
    assert INDIRECT <= _requirement_names()
