"""Componente reutilizable · tarjeta KPI."""

from __future__ import annotations

from dash import html

from evermart_dashboard import theme


def kpi_card(label: str, value: str, hint: str | None = None, color: str = theme.PRIMARY):
    return html.Div(
        className="kpi-card",
        style={
            "background": theme.SURFACE,
            "borderRadius": "12px",
            "padding": "18px 20px",
            "boxShadow": "0 1px 3px rgba(0,0,0,0.06)",
            "borderLeft": f"4px solid {color}",
            "minWidth": "170px",
            "flex": "1",
        },
        children=[
            html.Div(
                label.upper(),
                style={
                    "fontSize": "11px",
                    "letterSpacing": "0.08em",
                    "color": theme.MUTED,
                    "fontWeight": 600,
                },
            ),
            html.Div(
                value,
                style={
                    "fontSize": "26px",
                    "fontWeight": 700,
                    "color": theme.TEXT,
                    "marginTop": "6px",
                    "lineHeight": "1.1",
                },
            ),
            html.Div(
                hint or "",
                style={"fontSize": "12px", "color": theme.MUTED, "marginTop": "4px"},
            ),
        ],
    )
