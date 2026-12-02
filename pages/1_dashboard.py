"""Historical WASH dashboard."""
from __future__ import annotations

import sqlite3

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

from config.theme import COLORWAY
from modules.analysis.catalog import HORIZON_YEAR, LOCATIONS, TARGETS, THEMES
from modules.analysis.bootstrap import ensure_dataset
from modules.analysis.dataset import DatasetError
from modules.analysis.forecast import ForecastError, forecast_trend, scenario_range
from modules.i18n import t
from modules.services.sdg import SdgApiError
from modules.services import storage
from modules.services.worldbank import WorldBankError
from modules.ui.images import set_background, show
from modules.ui.layout import setup_page


def _rgba(hex_color: str, alpha: float) -> str:
    """Convert a theme hex color to an rgba string."""
    color = hex_color.lstrip("#")
    red, green, blue = (int(color[index : index + 2], 16) for index in (0, 2, 4))
    return f"rgba({red}, {green}, {blue}, {alpha})"


lang = setup_page("dashboard_title")
set_background("bg_accueil")
show("logo_symbole", width=100)
st.title(t("dashboard_title", lang))


@st.cache_data
def load_data(db_mtime: float) -> pd.DataFrame:
    """Load the unified dataset from SQLite."""
    return storage.load_observations()


def _db_mtime() -> float:
    """Return the database modification time, or zero when it is missing."""
    if storage.DEFAULT_DB_PATH.exists():
        return storage.DEFAULT_DB_PATH.stat().st_mtime
    return 0.0


try:
    if not storage.DEFAULT_DB_PATH.exists():
        with st.spinner(t("data_building", lang)):
            ensure_dataset()
    data = load_data(_db_mtime())
except (
    requests.RequestException,
    SdgApiError,
    WorldBankError,
    DatasetError,
    sqlite3.Error,
    OSError,
    ValueError,
    KeyError,
):
    st.error(t("data_unavailable", lang))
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
    st.plotly_chart(figure, width="stretch")

    if not st.toggle(t("projection_toggle", lang), key=f"proj_{indicator}"):
        continue

    available_locations = [location for location in LOCATIONS if location in set(series["location"])]
    if not available_locations:
        st.info(t("projection_unavailable", lang))
        continue
    location_labels = {location: t(f"loc_{location}", lang) for location in available_locations}
    default_location_index = available_locations.index("national") if "national" in available_locations else 0
    projection_location = st.selectbox(
        t("projection_location_label", lang),
        options=available_locations,
        index=default_location_index,
        format_func=location_labels.get,
        key=f"proj_loc_{indicator}",
    )
    location_series = series.loc[
        series["location"] == projection_location, ["year", "value"]
    ].sort_values("year")
    try:
        trend = forecast_trend(location_series, HORIZON_YEAR)
        scenarios = scenario_range(location_series, HORIZON_YEAR)
    except ForecastError:
        st.info(t("projection_unavailable", lang))
        continue

    st.subheader(t("projection_title", lang, year=HORIZON_YEAR))
    projection_frame = trend.frame[trend.frame["year"] >= trend.window_end]
    band_color = _rgba(COLORWAY[0], 0.18)
    projection_figure = go.Figure()
    projection_figure.add_trace(
        go.Scatter(
            x=projection_frame["year"],
            y=projection_frame["upper"],
            mode="lines",
            line={"color": band_color, "width": 0},
            showlegend=False,
            hoverinfo="skip",
        )
    )
    projection_figure.add_trace(
        go.Scatter(
            x=projection_frame["year"],
            y=projection_frame["lower"],
            mode="lines",
            line={"color": band_color, "width": 0},
            fill="tonexty",
            fillcolor=band_color,
            name=t("projection_interval_label", lang),
            legendrank=3,
        )
    )
    projection_figure.add_trace(
        go.Scatter(
            x=location_series["year"],
            y=location_series["value"],
            mode="markers+lines",
            line={"color": COLORWAY[0]},
            marker={"color": COLORWAY[0]},
            name=t("legend_observed", lang),
            legendrank=1,
        )
    )
    projection_figure.add_trace(
        go.Scatter(
            x=projection_frame["year"],
            y=projection_frame["fitted"],
            mode="lines",
            line={"color": COLORWAY[0], "dash": "dash"},
            name=t("legend_projection", lang),
            legendrank=2,
        )
    )
    projection_figure.update_xaxes(title_text=t("year_label", lang))
    projection_figure.update_yaxes(range=[0, 100], title_text=t("unit_percent_label", lang))
    projection_figure.update_layout(legend_title_text="")
    st.plotly_chart(projection_figure, width="stretch")

    projected_value = float(trend.frame.iloc[-1]["fitted"])
    st.caption(
        t(
            "projection_fit_info",
            lang,
            start=trend.window_start,
            end=trend.window_end,
            slope=f"{trend.slope:+.2f}",
        )
    )
    st.metric(
        label=t("projection_value", lang, year=HORIZON_YEAR),
        value=f"{projected_value:.1f}%",
    )
    scenario_low = float(scenarios["value"].min())
    scenario_high = float(scenarios["value"].max())
    st.caption(
        t(
            "projection_scenarios",
            lang,
            low=f"{scenario_low:.1f}%",
            high=f"{scenario_high:.1f}%",
        )
    )
    target = TARGETS[indicator]
    gap = abs(target - projected_value)
    st.caption(t("projection_gap", lang, target=f"{target:.0f}", gap=f"{gap:.1f}"))
    if projected_value <= 1e-9 or projected_value >= 100 - 1e-9:
        st.caption(t("projection_clipped", lang, year=HORIZON_YEAR))
    st.caption(t("projection_note", lang))

st.caption(t("estimates_note", lang))
st.caption(t("footer_sources", lang))
