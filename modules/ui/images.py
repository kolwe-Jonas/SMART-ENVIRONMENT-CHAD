# modules/ui/images.py
import re
from pathlib import Path

import streamlit as st

from config.theme import WHITE

IMG_DIR = Path("static/images")
EXTS = (".jpg", ".jpeg", ".png", ".webp")
BACKGROUND_POSITIONS = frozenset(
    {
        "center",
        "top",
        "bottom",
        "left",
        "right",
        "left top",
        "left center",
        "left bottom",
        "right top",
        "right center",
        "right bottom",
        "center top",
        "center bottom",
        "top center",
        "bottom center",
    }
)


def _find(name: str) -> Path:
    if re.fullmatch(r"[a-z0-9_]+", name) is None:
        raise ValueError(f"Invalid image name: {name!r}")
    for ext in EXTS:
        p = IMG_DIR / f"{name}{ext}"
        if p.is_file():
            return p
    raise ValueError(f"Image not found: {name!r}")


def _rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"


def set_background(name: str, veil: float = 0.6, position: str = "center") -> None:
    """Set the page background using an existing validated image."""
    p = _find(name)
    if isinstance(veil, bool) or not isinstance(veil, (int, float)) or not 0 <= veil <= 1:
        raise ValueError("Background veil must be between 0 and 1")
    if not isinstance(position, str) or position not in BACKGROUND_POSITIONS:
        raise ValueError("Invalid background position")
    v = _rgba(WHITE, veil)
    st.markdown(
        f"""<style>
        .stApp {{
            background: linear-gradient({v}, {v}),
                        url("/app/static/images/{p.name}") {position} / cover no-repeat fixed;
        }}
        </style>""",
        unsafe_allow_html=True,
    )


def show(name: str, **kwargs) -> None:
    """Display an existing validated image."""
    p = _find(name)
    st.image(str(p), **kwargs)
