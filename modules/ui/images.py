# modules/ui/images.py
from pathlib import Path

import streamlit as st

from config.theme import WHITE

IMG_DIR = Path("static/images")
EXTS = (".jpg", ".jpeg", ".png", ".webp")


def _find(name: str) -> Path | None:
    for ext in EXTS:
        p = IMG_DIR / f"{name}{ext}"
        if p.exists():
            return p
    return None


def _rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"


def set_background(name: str, veil: float = 0.6, position: str = "center") -> None:
    """Fond de page avec voile clair pour garder le texte lisible."""
    p = _find(name)
    if p is None:
        return  # image absente : la page reste utilisable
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
    """Affiche une image (bandeau, illustration, logo) si elle existe."""
    p = _find(name)
    if p is not None:
        st.image(str(p), **kwargs)
