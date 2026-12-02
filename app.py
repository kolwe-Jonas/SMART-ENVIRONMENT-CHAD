import streamlit as st

from modules.i18n import t
from modules.ui.images import set_background, show
from modules.ui.layout import setup_page

lang = setup_page("app_title")

set_background("bg_accueil")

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
