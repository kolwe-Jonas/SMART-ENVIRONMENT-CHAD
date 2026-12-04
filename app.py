"""Streamlit navigation router."""
import streamlit as st

from modules.i18n import DEFAULT_LANG, t

lang = st.session_state.get("lang", DEFAULT_LANG)
pages = [
    st.Page(
        "pages/0_home.py",
        title=t("nav_home", lang),
        icon=":material/home:",
        url_path="home",
        default=True,
    ),
    st.Page(
        "pages/1_dashboard.py",
        title=t("nav_dashboard", lang),
        icon=":material/monitoring:",
        url_path="dashboard",
    ),
    st.Page(
        "pages/2_import.py",
        title=t("nav_import", lang),
        icon=":material/upload_file:",
        url_path="import",
    ),
]
st.navigation(pages, position="top").run()
