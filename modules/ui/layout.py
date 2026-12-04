"""Shared Streamlit page setup."""
from __future__ import annotations

import streamlit as st

from modules.i18n import DEFAULT_LANG, SUPPORTED_LANGUAGES, is_rtl, t
from modules.ui.auth import render_account_box
from modules.ui.style import inject_global_css


def setup_page(title_key: str) -> str:
    """Configure a page and return the selected language."""
    lang = st.session_state.get("lang", DEFAULT_LANG)
    st.set_page_config(
        page_title=t(title_key, lang),
        page_icon="static/images/favicon.png",
    )
    lang = st.sidebar.selectbox(
        t("language_label", lang),
        options=list(SUPPORTED_LANGUAGES),
        format_func=SUPPORTED_LANGUAGES.get,
        key="lang",
    )
    if is_rtl(lang):
        st.markdown(
            """<style>
            [data-testid="stMain"] {
                direction: rtl;
                text-align: right;
            }
            </style>""",
            unsafe_allow_html=True,
        )
    inject_global_css()
    render_account_box(lang)
    return lang
