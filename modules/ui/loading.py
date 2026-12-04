"""Themed loading indicator for long operations (the CSS lives in modules/ui/style.py)."""
from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from html import escape

import streamlit as st


@contextmanager
def loading(message: str) -> Iterator[None]:
    """Show an animated circle and a message while the wrapped block runs, then remove them."""
    placeholder = st.empty()
    placeholder.markdown(
        f'<div class="smart-spinner"><span class="smart-spinner-circle"></span><span>{escape(message)}</span></div>',
        unsafe_allow_html=True,
    )
    try:
        yield
    finally:
        placeholder.empty()
