"""Static guards on the code base: colors only in the theme, raw HTML only in reviewed modules."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = [ROOT / "app.py", *ROOT.glob("pages/*.py"), *ROOT.glob("modules/**/*.py")]
HEX_COLOR = re.compile(r"#[0-9a-fA-F]{6}\b")
# Modules allowed to inject raw HTML/CSS: each call must only contain static or escaped content.
RAW_HTML_ALLOWED = {"layout.py", "style.py", "loading.py", "images.py"}


def test_no_hard_coded_colors_outside_the_theme():
    offenders: dict[str, list[int]] = {}
    for path in SOURCES:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if HEX_COLOR.search(line):
                offenders.setdefault(path.name, []).append(number)
    assert not offenders, f"Hard-coded colors found: {offenders}"


def test_raw_html_is_confined_to_reviewed_modules():
    offenders = sorted(
        path.name
        for path in SOURCES
        if "unsafe_allow_html=True" in path.read_text(encoding="utf-8") and path.name not in RAW_HTML_ALLOWED
    )
    assert not offenders, f"unsafe_allow_html used outside the reviewed modules: {offenders}"
