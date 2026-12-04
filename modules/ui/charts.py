"""Shared Plotly behavior: one hover, cursor and legend policy for every chart of the app."""
from __future__ import annotations

import plotly.graph_objects as go

from config.theme import DARK_GREEN, WHITE
from modules.i18n import is_rtl

# No toolbar, no zoom by scroll or double click: avoids accidental moves on touch screens.
PLOT_CONFIG = {"displayModeBar": False, "scrollZoom": False, "doubleClick": False, "responsive": True}


def style_figure(figure: go.Figure, lang: str, percent: bool = True) -> go.Figure:
    """Apply the shared interaction and layout rules to a figure and return it.

    - one hover box per x value listing every series, values with one decimal;
    - dotted vertical guide line following the pointer;
    - no drag (pan or zoom);
    - horizontal legend under the plot, right-aligned for right-to-left languages;
    - with percent=True the y axis spans 0 to 100 and ticks carry a % suffix.
    """
    rtl = is_rtl(lang)
    figure.update_layout(
        hovermode="x unified",
        dragmode=False,
        legend_title_text="",
        legend={
            "orientation": "h",
            "yanchor": "top",
            "y": -0.2,
            "xanchor": "right" if rtl else "left",
            "x": 1 if rtl else 0,
        },
        margin={"l": 10, "r": 10, "t": 30, "b": 10},
        hoverlabel={"bgcolor": WHITE, "bordercolor": DARK_GREEN, "font": {"color": DARK_GREEN}},
    )
    figure.update_xaxes(
        showspikes=True,
        spikemode="across",
        spikethickness=1,
        spikedash="dot",
        spikecolor=DARK_GREEN,
        tickformat="d",
    )
    figure.update_yaxes(hoverformat=".1f")
    if percent:
        figure.update_yaxes(range=[0, 100], ticksuffix=" %")
    return figure
