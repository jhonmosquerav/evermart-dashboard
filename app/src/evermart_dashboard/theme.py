"""Paleta y tema visual unificado · basado en principios de percepción del curso."""

from __future__ import annotations

# Paleta corporativa · cool blues + acento ámbar (alto contraste, daltónico-friendly)
PRIMARY = "#1f4e79"      # azul corporativo
SECONDARY = "#2e75b6"    # azul claro
ACCENT = "#f5b041"       # ámbar · para highlights
SUCCESS = "#27ae60"      # verde · sentiment positivo / champions
WARNING = "#e67e22"      # naranja · at-risk
DANGER = "#c0392b"       # rojo · lost / sentiment negativo
NEUTRAL = "#7f8c8d"      # gris medio
BG = "#f7f9fc"           # fondo claro
SURFACE = "#ffffff"
TEXT = "#1a202c"
MUTED = "#5a6472"

# Mapeos consistentes entre páginas
REGION_COLORS = {
    "South America": "#1f4e79",
    "Europe": "#2e75b6",
    "North America": "#f5b041",
    "Asia": "#8e44ad",
}

CATEGORY_COLORS = {
    "Books": "#2e75b6",
    "Clothing": "#e74c3c",
    "Electronics": "#1f4e79",
    "Home Decor": "#f5b041",
}

RFM_COLORS = {
    "Champions": "#27ae60",
    "Loyal": "#2e75b6",
    "Potential": "#f5b041",
    "At-Risk": "#e67e22",
    "Lost": "#7f8c8d",
}

SENTIMENT_COLORS = {
    "positive": "#27ae60",
    "neutral": "#7f8c8d",
    "negative": "#c0392b",
}

# Layout Plotly base · usa title_* para no colisionar con title="..." explícito
PLOTLY_LAYOUT_BASE = {
    "font": {"family": "Inter, system-ui, -apple-system, sans-serif", "color": TEXT},
    "paper_bgcolor": SURFACE,
    "plot_bgcolor": SURFACE,
    "margin": {"l": 48, "r": 24, "t": 48, "b": 48},
    "title_font": {"size": 16, "color": TEXT},
    "title_x": 0.01,
    "title_xanchor": "left",
    "hoverlabel": {"bgcolor": SURFACE, "bordercolor": PRIMARY},
}
