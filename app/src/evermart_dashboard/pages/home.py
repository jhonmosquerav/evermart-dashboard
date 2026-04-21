"""Página 1 · Resumen ejecutivo · pregunta de negocio + KPIs + narrativa."""

from __future__ import annotations

import dash
import plotly.graph_objects as go
from dash import dcc, html

from evermart_dashboard import config, theme
from evermart_dashboard.components import kpi_card
from evermart_dashboard.data_loader import load_master

dash.register_page(__name__, path="/", name="Resumen", order=1)


def _monthly_trend(df):
    monthly = (
        df.groupby(["Year", "Month"], observed=True)["Revenue"].sum().reset_index()
    )
    monthly["period"] = monthly["Year"].astype(str) + "-" + monthly["Month"].astype(str).str.zfill(2)
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=monthly["period"],
            y=monthly["Revenue"],
            mode="lines+markers",
            line={"color": theme.PRIMARY, "width": 3},
            marker={"size": 8, "color": theme.ACCENT},
            name="Revenue mensual",
            hovertemplate="%{x}<br>Revenue: $%{y:,.0f}<extra></extra>",
        )
    )
    fig.add_hline(
        y=monthly["Revenue"].mean(),
        line_dash="dot",
        line_color=theme.MUTED,
        annotation_text=f"Promedio: ${monthly['Revenue'].mean():,.0f}",
        annotation_position="top left",
    )
    fig.update_layout(
        **theme.PLOTLY_LAYOUT_BASE,
        title="Evolución mensual de Revenue · 2024",
        xaxis_title="Mes",
        yaxis_title="Revenue (USD)",
        height=340,
    )
    return fig


def layout():
    df = load_master()
    total_rev = df["Revenue"].sum()
    total_profit = df["GrossProfit"].sum()
    n_customers = df["CustomerID"].nunique()
    n_tx = len(df)
    avg_ticket = df["Revenue"].mean()
    margin = total_profit / total_rev * 100
    top_region = df.groupby("Region", observed=True)["Revenue"].sum().idxmax()
    champions = df[df["RFM_Segment"] == "Champions"]["CustomerID"].nunique()
    pct_champions = champions / n_customers * 100

    return html.Div(
        style={"padding": "24px 32px"},
        children=[
            # Encabezado con pregunta de negocio
            html.Div(
                style={
                    "background": f"linear-gradient(135deg, {theme.PRIMARY}, {theme.SECONDARY})",
                    "color": "white",
                    "padding": "28px 32px",
                    "borderRadius": "14px",
                    "marginBottom": "24px",
                },
                children=[
                    html.Div(
                        "GLOBAL INSIGHTS ANALYTICS · UNIDAD RETAIL",
                        style={
                            "fontSize": "11px",
                            "letterSpacing": "0.14em",
                            "opacity": 0.8,
                            "fontWeight": 600,
                        },
                    ),
                    html.H1(
                        "EverMart Online · Dashboard Ejecutivo 2024",
                        style={"margin": "8px 0", "fontSize": "30px", "fontWeight": 700},
                    ),
                    html.Div(
                        config.BUSINESS_QUESTION,
                        style={"fontSize": "14px", "opacity": 0.92, "lineHeight": "1.6", "maxWidth": "920px"},
                    ),
                ],
            ),
            # Fila KPIs principales
            html.Div(
                style={"display": "flex", "gap": "14px", "flexWrap": "wrap", "marginBottom": "18px"},
                children=[
                    kpi_card("Revenue total", f"${total_rev:,.0f}", "USD · 2024"),
                    kpi_card("Ticket promedio", f"${avg_ticket:,.0f}", "por transacción"),
                    kpi_card("GrossProfit", f"${total_profit:,.0f}", f"{margin:.1f}% margen ponderado", color=theme.SUCCESS),
                    kpi_card("Transacciones", f"{n_tx:,}", "operaciones 2024"),
                    kpi_card("Clientes activos", f"{n_customers}", f"{pct_champions:.1f}% Champions", color=theme.ACCENT),
                    kpi_card("Región líder", top_region, "por revenue", color=theme.SECONDARY),
                ],
            ),
            # Gráfico evolución temporal
            html.Div(
                style={
                    "background": theme.SURFACE,
                    "borderRadius": "12px",
                    "padding": "18px",
                    "boxShadow": "0 1px 3px rgba(0,0,0,0.06)",
                    "marginBottom": "20px",
                },
                children=[dcc.Graph(figure=_monthly_trend(df), config={"displaylogo": False})],
            ),
            # Insights principales (narrativa)
            html.Div(
                style={
                    "background": theme.SURFACE,
                    "borderRadius": "12px",
                    "padding": "24px",
                    "boxShadow": "0 1px 3px rgba(0,0,0,0.06)",
                },
                children=[
                    html.H3("Hallazgos clave", style={"color": theme.PRIMARY, "marginTop": 0}),
                    html.Ul(
                        style={"lineHeight": "1.8", "color": theme.TEXT},
                        children=[
                            html.Li([
                                html.B("Sudamérica lidera con $219K (31.8%)"),
                                " de revenue · ventaja estructural que se debe defender con programas de retención.",
                            ]),
                            html.Li([
                                html.B("Ticket promedio Norteamérica ($624)"),
                                " es el más bajo de las 4 regiones · brecha de ~$90 vs promedio. Oportunidad upsell.",
                            ]),
                            html.Li([
                                html.B(f"{champions} clientes Champions ({pct_champions:.1f}% de la base)"),
                                " concentran la mayor rentabilidad · programa fidelización prioritario.",
                            ]),
                            html.Li([
                                html.B("La base NO cumple Pareto 20/80"),
                                " · el top 20% de clientes concentra sólo ~35% del revenue (se necesita 61% para llegar a 80%). "
                                "Implicación: retención generalista > protección VIP aislada.",
                            ]),
                            html.Li([
                                html.B("Electronics es la categoría con menor margen (18%)"),
                                " pero alta rotación · trade-off volumen vs rentabilidad a gestionar.",
                            ]),
                        ],
                    ),
                    html.Div(
                        "Navega las pestañas superiores para profundizar en cada dimensión del análisis.",
                        style={"marginTop": "16px", "color": theme.MUTED, "fontSize": "13px", "fontStyle": "italic"},
                    ),
                ],
            ),
        ],
    )
