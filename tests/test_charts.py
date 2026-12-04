"""Tests for the shared chart policy (fictional data)."""
import plotly.graph_objects as go

from modules.ui.charts import PLOT_CONFIG, style_figure


def _figure() -> go.Figure:
    return go.Figure(go.Scatter(x=[2020, 2021], y=[10.0, 12.0], name="test"))


def test_interaction_policy():
    figure = style_figure(_figure(), "fr")
    assert figure.layout.hovermode == "x unified"
    assert figure.layout.dragmode is False
    assert figure.layout.legend.orientation == "h"
    assert figure.layout.xaxis.showspikes is True


def test_percent_axis_range_and_suffix():
    figure = style_figure(_figure(), "fr", percent=True)
    assert tuple(figure.layout.yaxis.range) == (0, 100)
    assert figure.layout.yaxis.ticksuffix == " %"


def test_free_axis_when_not_percent():
    figure = style_figure(_figure(), "fr", percent=False)
    assert figure.layout.yaxis.range is None


def test_legend_alignment_follows_text_direction():
    assert style_figure(_figure(), "fr").layout.legend.xanchor == "left"
    assert style_figure(_figure(), "ar").layout.legend.xanchor == "right"


def test_plot_config_disables_zoom_and_toolbar():
    assert PLOT_CONFIG["displayModeBar"] is False
    assert PLOT_CONFIG["scrollZoom"] is False
