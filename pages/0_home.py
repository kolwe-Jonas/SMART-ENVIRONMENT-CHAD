"""Public home page with data-backed WASH indicators."""
import streamlit as st

from modules.analysis.catalog import HOME_INDICATORS
from modules.analysis.indicators import latest_value
from modules.i18n import t
from modules.ui.data import get_observations
from modules.ui.images import set_background, show
from modules.ui.layout import setup_page

lang = setup_page("app_title")

set_background("bg_accueil")

show("logo_symbole", width=100)
st.title(t("app_title", lang))
st.subheader(t("home_tagline", lang))
st.write(t("home_intro", lang))

st.subheader(t("home_in_numbers", lang))
data = get_observations(lang, stop_on_error=False)
for indicator, column in zip(HOME_INDICATORS, st.columns(len(HOME_INDICATORS))):
    result = latest_value(data, indicator)
    if result is None:
        continue
    with column:
        st.metric(
            label=t(f"ind_{indicator}", lang),
            value=f"{result.value:.1f}%",
            delta=f"{result.delta:+.1f}",
            delta_color="inverse" if indicator == "open_defecation" else "normal",
        )
        st.caption(t("latest_year_caption", lang, year=result.year))
        st.caption(t("change_since_caption", lang, year=result.first_year))

water_column, sanitation_column, hygiene_column = st.columns(3)

with water_column:
    with st.container(border=True):
        show("illus_eau", width=220)
        st.subheader(t("section_water", lang))
        st.write(t("home_card_water", lang))
        theme = "water"
        if st.button(t("open_dashboard", lang), key=f"open_{theme}"):
            st.session_state["dashboard_theme"] = theme
            st.switch_page("pages/1_dashboard.py")

with sanitation_column:
    with st.container(border=True):
        show("illus_assainissement", width=220)
        st.subheader(t("section_sanitation", lang))
        st.write(t("home_card_sanitation", lang))
        theme = "sanitation"
        if st.button(t("open_dashboard", lang), key=f"open_{theme}"):
            st.session_state["dashboard_theme"] = theme
            st.switch_page("pages/1_dashboard.py")

with hygiene_column:
    with st.container(border=True):
        show("illus_hygiene", width=220)
        st.subheader(t("section_hygiene", lang))
        st.write(t("home_card_hygiene", lang))
        theme = "hygiene"
        if st.button(t("open_dashboard", lang), key=f"open_{theme}"):
            st.session_state["dashboard_theme"] = theme
            st.switch_page("pages/1_dashboard.py")

with st.container(border=True):
    st.subheader(t("import_title", lang))
    st.write(t("import_intro", lang))
    st.page_link("pages/2_import.py", label=t("nav_import", lang))

st.caption(t("estimates_note", lang))
st.caption(t("footer_sources", lang))
