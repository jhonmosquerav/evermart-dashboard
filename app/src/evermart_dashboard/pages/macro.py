"""Página 5 · Contexto macro · FX ↔ ventas · integración fuente 2 (Frankfurter API)."""

from __future__ import annotations

import dash
import plotly.graph_objects as go
from dash import dcc, html
from plotly.subplots import make_subplots

from evermart_dashboard import theme
from evermart_dashboard.components import kpi_card
from evermart_dashboard.data_loader import load_fx, load_master

dash.register_page(__name__, path="/macro", name="Macro", order=5)


def _fx_trend(fx):
    if fx.empty:
        return go.Figure().add_annotation(text="Sin datos FX", showarrow=False)
    fig = go.Figure()
    for col, color in [("BRL", theme.PRIMARY), ("MXN", theme.ACCENT), ("EUR", theme.SECONDARY)]:
        if col in fx.columns:
            fig.add_trace(
                go.Scatter(
                    x=fx["date"],
                    y=fx[col],
                    mode="lines",
                    name=f"{col}/USD",
                    line={"color": color, "width": 2},
                )
            )
    fig.update_layout(
        **theme.PLOTLY_LAYOUT_BASE,
        title="Tipos de cambio vs USD · Frankfurter (ECB) · 2024",
        xaxis_title="Fecha",
        yaxis_title="Moneda local por USD",
        height=380,
        legend={"orientation": "h", "y": -0.18},
    )
    return fig


def _fx_vs_revenue(master, fx):
    if fx.empty:
        return go.Figure().add_annotation(text="Sin datos FX", showarrow=False)

    monthly_rev = (
        master.groupby(["Year", "Month"], observed=True)["Revenue"].sum().reset_index()
    )
    monthly_rev["date"] = pd_to_month(monthly_rev)

    fx_monthly = fx.copy()
    fx_monthly["year"] = fx_monthly["date"].dt.year
    fx_monthly["month"] = fx_monthly["date"].dt.month
    fx_monthly_agg = fx_monthly.groupby(["year", "month"])["BRL"].mean().reset_index()
    fx_monthly_agg["date"] = pd_to_month_y_m(fx_monthly_agg)

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(
            x=monthly_rev["date"],
            y=monthly_rev["Revenue"],
            name="Revenue mensual (USD)",
            marker={"color": theme.PRIMARY, "opacity": 0.75},
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=fx_monthly_agg["date"],
            y=fx_monthly_agg["BRL"],
            name="BRL/USD promedio",
            mode="lines+markers",
            line={"color": theme.ACCENT, "width": 3},
        ),
        secondary_y=True,
    )
    fig.update_layout(
        **theme.PLOTLY_LAYOUT_BASE,
        title="Revenue mensual vs tipo de cambio BRL/USD · 2024",
        height=380,
        legend={"orientation": "h", "y": -0.2},
        barmode="group",
    )
    fig.update_yaxes(title_text="Revenue USD", secondary_y=False)
    fig.update_yaxes(title_text="BRL/USD", secondary_y=True)
    return fig


def _revenue_local(master):
    if "RevenueLocal" not in master.columns or master["RevenueLocal"].isna().all():
        return go.Figure().add_annotation(text="Sin datos de conversión local", showarrow=False)

    agg = (
        master.groupby("Region", observed=True)
        .agg(RevenueUSD=("Revenue", "sum"), RevenueLocal=("RevenueLocal", "sum"))
        .reset_index()
    )

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=agg["Region"],
            y=agg["RevenueUSD"],
            name="Revenue USD",
            marker={"color": theme.PRIMARY},
            text=[f"${v:,.0f}" for v in agg["RevenueUSD"]],
            textposition="outside",
        )
    )
    fig.update_layout(
        **theme.PLOTLY_LAYOUT_BASE,
        title="Revenue por región en USD (referencia)",
        yaxis_title="Revenue (USD)",
        height=320,
        showlegend=False,
    )
    return fig


def layout():
    master = load_master()
    fx = load_fx()

    has_fx = not fx.empty
    fx_days = len(fx) if has_fx else 0
    brl_min = fx["BRL"].min() if has_fx else None
    brl_max = fx["BRL"].max() if has_fx else None
    brl_vol = (brl_max - brl_min) / brl_min * 100 if has_fx else None

    return html.Div(
        style={"padding": "24px 32px"},
        children=[
            html.H2("Contexto macro · FX y ventas", style={"color": theme.PRIMARY}),
            html.Div(
                "Fuente 2 · Frankfurter API (European Central Bank · datos abiertos). "
                "Contexto regional FX para evaluar exposición cambiaria del portafolio.",
                style={"color": theme.MUTED, "marginBottom": "20px", "fontSize": "13px"},
            ),
            # KPIs
            html.Div(
                style={"display": "flex", "gap": "14px", "flexWrap": "wrap", "marginBottom": "18px"},
                children=[
                    kpi_card("Días FX", f"{fx_days}", "cobertura 2024"),
                    kpi_card(
                        "Rango BRL/USD",
                        f"{brl_min:.2f} - {brl_max:.2f}" if has_fx else "—",
                        "min → max",
                        color=theme.ACCENT,
                    ),
                    kpi_card(
                        "Volatilidad BRL",
                        f"{brl_vol:.1f}%" if has_fx else "—",
                        "rango / mínimo",
                        color=theme.WARNING,
                    ),
                    kpi_card(
                        "Fuentes integradas",
                        "5",
                        "Kaggle (3) + API + sintético",
                        color=theme.SUCCESS,
                    ),
                ],
            ),
            # Gráficos
            html.Div(
                style={"background": theme.SURFACE, "borderRadius": "12px", "padding": "14px", "boxShadow": "0 1px 3px rgba(0,0,0,0.06)", "marginBottom": "16px"},
                children=[dcc.Graph(figure=_fx_trend(fx), config={"displaylogo": False})],
            ),
            html.Div(
                style={"background": theme.SURFACE, "borderRadius": "12px", "padding": "14px", "boxShadow": "0 1px 3px rgba(0,0,0,0.06)", "marginBottom": "16px"},
                children=[dcc.Graph(figure=_fx_vs_revenue(master, fx), config={"displaylogo": False})],
            ),
            html.Div(
                style={"background": theme.SURFACE, "borderRadius": "12px", "padding": "14px", "boxShadow": "0 1px 3px rgba(0,0,0,0.06)"},
                children=[dcc.Graph(figure=_revenue_local(master), config={"displaylogo": False})],
            ),
            html.Div(
                style={
                    "marginTop": "20px",
                    "background": theme.SURFACE,
                    "borderRadius": "12px",
                    "padding": "20px",
                    "boxShadow": "0 1px 3px rgba(0,0,0,0.06)",
                },
                children=[
                    html.H4("Fuentes integradas · cumplimiento de rúbrica", style={"color": theme.PRIMARY, "marginTop": 0}),
                    html.Ul(
                        children=[
                            html.Li([html.B("1. Customers.csv · Kaggle"), " · base de clientes (200 registros)"]),
                            html.Li([html.B("2. Products.csv · Kaggle"), " · catálogo de productos (100 SKUs)"]),
                            html.Li([html.B("3. Transactions.csv · Kaggle"), " · transacciones 2024 (1000 tx)"]),
                            html.Li([html.B("4. Frankfurter API · ECB"), " · FX histórico BRL, EUR, MXN vs USD (~257 días 2024) · API pública"]),
                            html.Li([html.B("5. Reseñas sintéticas"), " · 400 reseñas top 20 productos con sentiment · dato no estructurado (JSON anidado con texto libre)"]),
                        ],
                        style={"lineHeight": "1.8", "color": theme.TEXT},
                    ),
                ],
            ),
        ],
    )


def pd_to_month(df):
    import pandas as pd

    return pd.to_datetime(df["Year"].astype(str) + "-" + df["Month"].astype(str).str.zfill(2) + "-01")


def pd_to_month_y_m(df):
    import pandas as pd

    return pd.to_datetime(df["year"].astype(str) + "-" + df["month"].astype(str).str.zfill(2) + "-01")
