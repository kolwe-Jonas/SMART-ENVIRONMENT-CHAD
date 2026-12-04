"""Shared CSS styling based on the project theme."""
from __future__ import annotations

import streamlit as st

from config.theme import DARK_GREEN, LIGHT_GRAY, WHITE


def rgba(hex_color: str, alpha: float) -> str:
    """Convert a theme hex color to an rgba string."""
    color = hex_color.lstrip("#")
    red, green, blue = (int(color[index : index + 2], 16) for index in (0, 2, 4))
    return f"rgba({red}, {green}, {blue}, {alpha})"


def inject_global_css() -> None:
    """Apply shared page styling using the centralized theme colors."""
    st.markdown(
        f"""<style>
        [data-testid="stMainBlockContainer"],
        [data-testid="stMain"] .block-container {{
            background-color: {rgba(WHITE, 0.93)};
            border-radius: 16px;
            padding: 2rem 2.5rem;
            margin-top: 1.5rem;
        }}
        [data-testid="stMetric"] {{
            background-color: {LIGHT_GRAY};
            border-radius: 12px;
            padding: 0.8rem 1rem;
        }}
        h1, h2, h3 {{
            color: {DARK_GREEN};
        }}
        [data-testid="stVerticalBlockBorderWrapper"] {{
            border-radius: 12px;
        }}
        </style>""",
        unsafe_allow_html=True,
    )
