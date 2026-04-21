"""Página 2 · Análisis regional · distribución geográfica y comportamiento por región."""

from __future__ import annotations

import dash
import plotly.express as px
import plotly.graph_objects as go
from dash import Input, Output, callback, dcc, html

from evermart_dashboard import theme
from evermart_dashboard.components import kpi_card
from evermart_dashboard.data_loader import load_master

dash.register_page(__name__, path="/regional", name="Regional", order=2)


CATEGORIES_ALL = ["Books", "Clothing", "Electronics", "Home Decor"]


def _region_bar(df):
    agg = (
        df.groupby("Region", observed=True)
        .agg(Revenue=("Revenue", "sum"), N_tx=("TransactionID", "count"), Ticket=("Revenue", "mean"))
        .reset_index()
        .sort_values("Revenue", ascending=True)
    )
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=agg["Region"],
            x=agg["Revenue"],
            orientation="h",
            marker={"color": [theme.REGION_COLORS[r] for r in agg["Region"]]},
            text=[f"${v:,.0f}" for v in agg["Revenue"]],
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Revenue: $%{x:,.0f}<br>Transacciones: %{customdata[0]:,}<br>Ticket: $%{customdata[1]:,.0f}<extra></extra>",
            customdata=agg[["N_tx", "Ticket"]].values,
        )
    )
    fig.update_layout(
        **theme.PLOTLY_LAYOUT_BASE,
        title="Revenue total por región",
        xaxis_title="Revenue (USD)",
        yaxis_title="",
        height=320,
        showlegend=False,
    )
    return fig


def _category_region_stacked(df):
    agg = df.groupby(["Region", "Category"], observed=True)["Revenue"].sum().reset_index()
    fig = px.bar(
        agg,
        x="Region",
        y="Revenue",
        color="Category",
        color_discrete_map=theme.CATEGORY_COLORS,
        barmode="stack",
        text_auto=".2s",
    )
    fig.update_layout(
        **theme.PLOTLY_LAYOUT_BASE,
        title="Mix de categoría por región",
        xaxis_title="",
        yaxis_title="Revenue (USD)",
        height=340,
        legend={"orientation": "h", "y": -0.2},
    )
    return fig


def _ticket_comparison(df):
    agg = df.groupby("Region", observed=True)["Revenue"].mean().reset_index()
    overall = df["Revenue"].mean()
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=agg["Region"],
            y=agg["Revenue"],
            marker={"color": [theme.REGION_COLORS[r] for r in agg["Region"]]},
            text=[f"${v:,.0f}" for v in agg["Revenue"]],
            textposition="outside",
        )
    )
    fig.add_hline(
        y=overall,
        line_dash="dot",
        line_color=theme.DANGER,
    )
    # Anotación flotante en coordenadas de paper (fuera del área de las barras)
    # evita la sobreposición con la etiqueta de Asia cuando está cerca del promedio.
    # Anotación flotante dentro del plot area, esquina superior derecha.
    # Evita la sobreposición con la etiqueta de Asia (que cae sobre la línea
    # cuando el ticket regional se acerca al promedio global).
    fig.add_annotation(
        xref="paper", yref="paper",
        x=0.99, y=0.96,
        xanchor="right", yanchor="top",
        text=f"<span style='color:{theme.DANGER}'>┈┈</span> Promedio global: ${overall:,.0f}",
        showarrow=False,
        font={"size": 11, "color": theme.MUTED},
        bgcolor="rgba(255,255,255,0.9)",
        bordercolor="rgba(0,0,0,0.08)",
        borderwidth=1,
        borderpad=4,
    )
    y_max = agg["Revenue"].max() * 1.18  # headroom: etiquetas de barra no quedan pegadas al tope
    fig.update_layout(
        **theme.PLOTLY_LAYOUT_BASE,
        title="Ticket promedio por región (gap vs promedio global)",
        xaxis_title="",
        yaxis_title="Ticket promedio (USD)",
        yaxis={"range": [0, y_max]},
        height=340,
        showlegend=False,
    )
    return fig


def layout():
    df = load_master()
    return html.Div(
        style={"padding": "24px 32px"},
        children=[
            html.H2("Análisis regional", style={"color": theme.PRIMARY}),
            html.Div(
                "Pregunta: ¿Dónde está el revenue, y dónde están las brechas de ticket promedio?",
                style={"color": theme.MUTED, "marginBottom": "20px"},
            ),
            # Filtros
            html.Div(
                style={"display": "flex", "gap": "16px", "marginBottom": "16px", "flexWrap": "wrap"},
                children=[
                    html.Div(
                        style={"flex": "1", "minWidth": "240px"},
                        children=[
                            html.Label("Categorías", style={"fontWeight": 600, "fontSize": "12px", "color": theme.MUTED}),
                            dcc.Dropdown(
                                id="regional-cat-filter",
                                options=[{"label": c, "value": c} for c in CATEGORIES_ALL],
                                value=CATEGORIES_ALL,
                                multi=True,
                                clearable=False,
                            ),
                        ],
                    ),
                    html.Div(
                        style={"flex": "2", "minWidth": "300px"},
                        children=[
                            html.Label("Rango de fechas", style={"fontWeight": 600, "fontSize": "12px", "color": theme.MUTED}),
                            dcc.DatePickerRange(
                                id="regional-date-filter",
                                min_date_allowed=df["TransactionDate"].min().date(),
                                max_date_allowed=df["TransactionDate"].max().date(),
                                start_date=df["TransactionDate"].min().date(),
                                end_date=df["TransactionDate"].max().date(),
                                display_format="YYYY-MM-DD",
                            ),
                        ],
                    ),
                ],
            ),
            # KPIs
            html.Div(id="regional-kpis", style={"display": "flex", "gap": "14px", "flexWrap": "wrap", "marginBottom": "18px"}),
            # Gráficos
            html.Div(
                style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "16px"},
                children=[
                    html.Div(
                        style={"background": theme.SURFACE, "borderRadius": "12px", "padding": "14px", "boxShadow": "0 1px 3px rgba(0,0,0,0.06)"},
                        children=[dcc.Graph(id="regional-bar", config={"displaylogo": False})],
                    ),
                    html.Div(
                        style={"background": theme.SURFACE, "borderRadius": "12px", "padding": "14px", "boxShadow": "0 1px 3px rgba(0,0,0,0.06)"},
                        children=[dcc.Graph(id="regional-ticket", config={"displaylogo": False})],
                    ),
                ],
            ),
            html.Div(
                style={"background": theme.SURFACE, "borderRadius": "12px", "padding": "14px", "boxShadow": "0 1px 3px rgba(0,0,0,0.06)", "marginTop": "16px"},
                children=[dcc.Graph(id="regional-stacked", config={"displaylogo": False})],
            ),
        ],
    )


@callback(
    Output("regional-kpis", "children"),
    Output("regional-bar", "figure"),
    Output("regional-ticket", "figure"),
    Output("regional-stacked", "figure"),
    Input("regional-cat-filter", "value"),
    Input("regional-date-filter", "start_date"),
    Input("regional-date-filter", "end_date"),
)
def _update(categories, start_date, end_date):
    df = load_master()
    if categories:
        df = df[df["Category"].isin(categories)]
    if start_date and end_date:
        mask = (df["TransactionDate"].dt.date >= pd_dt(start_date)) & (
            df["TransactionDate"].dt.date <= pd_dt(end_date)
        )
        df = df[mask]

    total_rev = df["Revenue"].sum()
    n_tx = len(df)
    avg_ticket = df["Revenue"].mean() if n_tx else 0
    top_region = df.groupby("Region", observed=True)["Revenue"].sum().idxmax() if n_tx else "—"

    kpis = [
        kpi_card("Revenue filtrado", f"${total_rev:,.0f}", f"{n_tx:,} tx"),
        kpi_card("Ticket promedio", f"${avg_ticket:,.0f}", "USD"),
        kpi_card("Región líder", str(top_region), "en selección", color=theme.ACCENT),
    ]
    return kpis, _region_bar(df), _ticket_comparison(df), _category_region_stacked(df)


def pd_dt(s):
    import pandas as pd

    return pd.to_datetime(s).date()
