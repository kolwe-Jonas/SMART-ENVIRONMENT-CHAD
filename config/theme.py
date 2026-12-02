# config/theme.py - palette unique du projet
import plotly.graph_objects as go
import plotly.io as pio

# Toute modification des couleurs passe par ce fichier uniquement
DARK_GREEN = "#14532D"   # texte, titres
GREEN = "#22C55E"        # action principale, succes
WATER_BLUE = "#0EA5E9"   # eau, accent des graphiques
WHITE = "#FFFFFF"
LIGHT_GRAY = "#F1F5F9"   # fonds, grilles

COLORWAY = [WATER_BLUE, GREEN, DARK_GREEN]

_spike = dict(
    showspikes=True, spikemode="across", spikesnap="cursor",
    spikethickness=1, spikedash="dot", spikecolor=WATER_BLUE,
)

pio.templates["sec"] = go.layout.Template(
    layout=go.Layout(
        colorway=COLORWAY,
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
        font=dict(family="Inter, Arial, sans-serif", color=DARK_GREEN),
        hovermode="x unified",  # une infobulle par annee, toutes series
        hoverlabel=dict(bgcolor=WHITE, bordercolor=GREEN),
        xaxis=dict(gridcolor=LIGHT_GRAY, **_spike),
        yaxis=dict(gridcolor=LIGHT_GRAY, **_spike),
        margin=dict(l=40, r=20, t=50, b=40),
    )
)
pio.templates.default = "sec"
