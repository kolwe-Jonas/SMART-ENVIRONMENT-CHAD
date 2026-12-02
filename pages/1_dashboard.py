"""Historical WASH dashboard."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from config.theme import COLORWAY
from modules.analysis.catalog import LOCATIONS, THEMES
from modules.i18n import t
from modules.services import storage
from modules.ui.images import set_background, show
from modules.ui.layout import setup_page

lang = setup_page("dashboard_title")
set_background("bg_accueil")
show("logo_symbole", width=100)
st.title(t("dashboard_title", lang))
st.subheader(t("home_tagline", lang))
st.write(t("home_intro", lang))


@st.cache_data
def load_data() -> pd.DataFrame:
    """Load the unified dataset from SQLite."""
    return storage.load_observations()


try:
    data = load_data()
except FileNotFoundError:
    st.warning(t("data_missing", lang))
    st.stop()

theme_labels = {theme: t(f"section_{theme}", lang) for theme in THEMES}
selected_theme = st.radio(
    t("theme_label", lang),
    options=list(THEMES),
    format_func=theme_labels.get,
    horizontal=True,
)

for indicator in THEMES[selected_theme]:
    series = data[data["indicator"] == indicator].sort_values(["year", "location"])
    if series.empty:
        continue

    st.subheader(t(f"ind_{indicator}", lang))
    first_year = int(series["year"].min())
    latest_year = int(series["year"].max())
    metric_columns = st.columns(len(LOCATIONS))

    for location, column in zip(LOCATIONS, metric_columns):
        location_series = series[series["location"] == location].sort_values("year")
        if location_series.empty:
            continue
        first_value = float(location_series.iloc[0]["value"])
        latest_value = float(location_series.iloc[-1]["value"])
        delta = latest_value - first_value
        with column:
            st.metric(
                label=t(f"loc_{location}", lang),
                value=f"{latest_value:.1f}%",
                delta=f"{delta:+.1f}",
                delta_color="inverse" if indicator == "open_defecation" else "normal",
            )

    st.caption(t("latest_year_caption", lang, year=latest_year))
    st.caption(t("change_since_caption", lang, year=first_year))

    chart_data = series[series["location"].isin(LOCATIONS)].copy()
    chart_data["location_label"] = chart_data["location"].map(
        {location: t(f"loc_{location}", lang) for location in LOCATIONS}
    )
    figure = px.line(
        chart_data,
        x="year",
        y="value",
        color="location_label",
        color_discrete_sequence=COLORWAY,
        labels={"location_label": ""},
        template="sec",
    )
    figure.update_xaxes(title_text=t("year_label", lang))
    figure.update_yaxes(range=[0, 100], title_text=t("unit_percent_label", lang))
    figure.update_layout(legend_title_text="")
    st.plotly_chart(figure, use_container_width=True)

st.caption(t("estimates_note", lang))
st.caption(t("footer_sources", lang))
