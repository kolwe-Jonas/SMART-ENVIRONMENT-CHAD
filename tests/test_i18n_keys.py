"""Every literal i18n key used in the code must exist in fr.json (catches typos such as a wrong key name)."""
import json
import re
from pathlib import Path

from modules.i18n import I18N_DIR

ROOT = Path(__file__).resolve().parent.parent
CALL = re.compile(r"""\bt\(\s*(["'])([a-z0-9_]+)\1""")
SOURCES = [ROOT / "app.py", *ROOT.glob("pages/*.py"), *ROOT.glob("modules/**/*.py")]


def test_every_literal_translation_key_exists():
    keys = set(json.loads((I18N_DIR / "fr.json").read_text(encoding="utf-8")))
    missing: dict[str, list[str]] = {}
    for path in SOURCES:
        for _, key in CALL.findall(path.read_text(encoding="utf-8")):
            if key not in keys:
                missing.setdefault(key, []).append(path.name)
    assert not missing, f"Unknown translation keys: {missing}"
