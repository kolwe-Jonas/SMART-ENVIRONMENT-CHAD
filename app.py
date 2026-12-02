import streamlit as st

from modules.i18n import DEFAULT_LANG, SUPPORTED_LANGUAGES, is_rtl, t
from modules.ui.images import set_background, show

lang = st.session_state.get("lang", DEFAULT_LANG)

st.set_page_config(
    page_title=t("app_title", lang),
    page_icon="static/images/favicon.png",
)

lang = st.sidebar.selectbox(
    t("language_label", lang),
    options=list(SUPPORTED_LANGUAGES),
    format_func=SUPPORTED_LANGUAGES.get,
    key="lang",
)

set_background("bg_accueil")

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

show("logo_symbole", width=100)
st.title(t("app_title", lang))
st.subheader(t("home_tagline", lang))
st.write(t("home_intro", lang))

water_column, sanitation_column, hygiene_column = st.columns(3)

with water_column:
    show("illus_eau", width=220)
    st.subheader(t("section_water", lang))

with sanitation_column:
    show("illus_assainissement", width=220)
    st.subheader(t("section_sanitation", lang))

with hygiene_column:
    show("illus_hygiene", width=220)
    st.subheader(t("section_hygiene", lang))

st.markdown("---")
st.caption(t("footer_sources", lang))
