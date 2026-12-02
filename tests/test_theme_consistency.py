"""Check that every color in .streamlit/config.toml also exists in config/theme.py."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEX = r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b"
TOML_COLOR = re.compile(r'([\w.]+)\s*=\s*["\'](' + HEX + r')["\']')


def _toml_theme_colors() -> dict[str, str]:
    """Return {section.key: hex} for every color found in [theme*] sections."""
    colors: dict[str, str] = {}
    section = ""
    text = (ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8")
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            section = stripped.strip("[]").strip()
            continue
        if section == "theme" or section.startswith("theme."):
            match = TOML_COLOR.match(stripped)
            if match:
                colors[f"{section}.{match.group(1)}"] = match.group(2).lower()
    return colors


def _theme_py_colors() -> set[str]:
    """Return every hex color written in config/theme.py (lowercase)."""
    text = (ROOT / "config" / "theme.py").read_text(encoding="utf-8")
    return {color.lower() for color in re.findall(HEX, text)}


def test_toml_declares_theme_colors() -> None:
    assert _toml_theme_colors(), "No hex color found in the [theme] section of config.toml"


def test_toml_colors_exist_in_theme_py() -> None:
    theme_colors = _theme_py_colors()
    assert theme_colors, "No hex color found in config/theme.py"
    missing = {k: v for k, v in _toml_theme_colors().items() if v not in theme_colors}
    assert not missing, f"Colors in config.toml but absent from theme.py: {missing}"
