"""Página 3 · Clientes · RFM correcto a nivel cliente + Pareto 80/20."""

from __future__ import annotations

import dash
import plotly.express as px
import plotly.graph_objects as go
from dash import dcc, html

from evermart_dashboard import theme
from evermart_dashboard.components import kpi_card
from evermart_dashboard.data_loader import load_master

dash.register_page(__name__, path="/clientes", name="Clientes", order=3)


def _rfm_treemap(df):
    customers_df = df.drop_duplicates("CustomerID")
    agg = customers_df.groupby("RFM_Segment", observed=True).size().reset_index(name="n_customers")

    rev_by_seg = (
        df.groupby("RFM_Segment", observed=True)["Revenue"]
        .sum()
        .reset_index()
        .rename(columns={"Revenue": "revenue"})
    )
    agg = agg.merge(rev_by_seg, on="RFM_Segment")

    fig = px.treemap(
        agg,
        path=[px.Constant("Clientes"), "RFM_Segment"],
        values="revenue",
        color="RFM_Segment",
        color_discrete_map=theme.RFM_COLORS,
        custom_data=["n_customers"],
    )
    fig.update_traces(
        texttemplate="<b>%{label}</b><br>$%{value:,.0f}<br>%{customdata[0]} clientes",
        hovertemplate="<b>%{label}</b><br>Revenue: $%{value:,.0f}<br>Clientes: %{customdata[0]}<extra></extra>",
    )
    fig.update_layout(**theme.PLOTLY_LAYOUT_BASE, title="Segmentación RFM · revenue × segmento", height=380)
    return fig


def _pareto_chart(df):
    customer_rev = (
        df.groupby("CustomerID", observed=True)["Revenue"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    customer_rev["cum_rev"] = customer_rev["Revenue"].cumsum()
    customer_rev["pct_cum_rev"] = customer_rev["cum_rev"] / customer_rev["Revenue"].sum() * 100
    customer_rev["pct_customers"] = (customer_rev.index + 1) / len(customer_rev) * 100

    # Encontrar el umbral 80%
    threshold_idx = (customer_rev["pct_cum_rev"] >= 80).idxmax()
    threshold_pct_cust = customer_rev.loc[threshold_idx, "pct_customers"]

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=customer_rev["pct_customers"],
            y=customer_rev["pct_cum_rev"],
            mode="lines",
            line={"color": theme.PRIMARY, "width": 3},
            fill="tozeroy",
            fillcolor="rgba(31, 78, 121, 0.15)",
            hovertemplate="%{x:.0f}%% de clientes → %{y:.1f}%% del revenue<extra></extra>",
        )
    )
    # Línea de referencia del Pareto ideal (20/80)
    fig.add_trace(
        go.Scatter(
            x=[20, 20], y=[0, 100],
            mode="lines",
            line={"color": theme.MUTED, "dash": "dot", "width": 1},
            hoverinfo="skip",
            showlegend=False,
        )
    )
    # Top 20% real
    top20_cum = customer_rev.loc[int(len(customer_rev) * 0.2) - 1, "pct_cum_rev"]
    fig.add_hline(y=80, line_dash="dash", line_color=theme.DANGER)
    fig.add_vline(
        x=threshold_pct_cust,
        line_dash="dash",
        line_color=theme.DANGER,
        annotation_text=f"{threshold_pct_cust:.0f}% clientes → 80% revenue",
        annotation_position="top right",
    )
    fig.add_annotation(
        x=20, y=top20_cum,
        text=f"Top 20% = {top20_cum:.0f}% revenue<br>(Pareto ideal: 80%)",
        showarrow=True,
        arrowhead=2,
        ax=40, ay=-30,
        bgcolor="rgba(255,255,255,0.85)",
        bordercolor=theme.WARNING,
        borderwidth=1,
    )
    fig.update_layout(
        **theme.PLOTLY_LAYOUT_BASE,
        title="Curva de Pareto · base plana, NO 20/80",
        xaxis_title="% acumulado de clientes (ranked)",
        yaxis_title="% acumulado de revenue",
        height=360,
    )
    return fig


def _rfm_scatter(df):
    customers_df = df.groupby(
        ["CustomerID", "RFM_Segment", "Region"], observed=True
    ).agg(
        Revenue=("Revenue", "sum"),
        Frequency=("TransactionID", "count"),
        LastTx=("TransactionDate", "max"),
    ).reset_index()
    customers_df["Recency"] = (customers_df["LastTx"].max() - customers_df["LastTx"]).dt.days

    fig = px.scatter(
        customers_df,
        x="Recency",
        y="Revenue",
        size="Frequency",
        color="RFM_Segment",
        color_discrete_map=theme.RFM_COLORS,
        hover_data=["CustomerID", "Region", "Frequency"],
        size_max=28,
    )
    fig.update_layout(
        **theme.PLOTLY_LAYOUT_BASE,
        title="Clientes · Recency (días) vs Monetary · tamaño = Frequency",
        xaxis_title="Recency (días desde última compra)",
        yaxis_title="Monetary · Revenue total (USD)",
        height=400,
        legend={"orientation": "h", "y": -0.18},
    )
    fig.update_xaxes(autorange="reversed")  # menos días a la derecha (mejor)
    return fig


def layout():
    df = load_master()
    customers_df = df.drop_duplicates("CustomerID")
    n_customers = len(customers_df)
    champions = customers_df[customers_df["RFM_Segment"] == "Champions"]
    lost = customers_df[customers_df["RFM_Segment"] == "Lost"]
    at_risk = customers_df[customers_df["RFM_Segment"] == "At-Risk"]

    rev_champions = df[df["RFM_Segment"] == "Champions"]["Revenue"].sum()
    rev_total = df["Revenue"].sum()

    return html.Div(
        style={"padding": "24px 32px"},
        children=[
            html.H2("Clientes · segmentación RFM", style={"color": theme.PRIMARY}),
            html.Div(
                "Corrección metodológica: segmentación a nivel CustomerID (no por transacción). "
                "RFM calculado sobre Recency (días desde última compra), Frequency (número de tx) y Monetary (revenue acumulado). "
                "Hallazgo relevante: la base NO cumple Pareto 20/80 · el top 20% de clientes sólo concentra ~35% del revenue. "
                "Implicación estratégica: la retención generalista pesa más que la protección VIP.",
                style={"color": theme.MUTED, "marginBottom": "20px", "fontSize": "13px"},
            ),
            # KPIs
            html.Div(
                style={"display": "flex", "gap": "14px", "flexWrap": "wrap", "marginBottom": "18px"},
                children=[
                    kpi_card("Clientes totales", f"{n_customers}", "base activa"),
                    kpi_card("Champions", f"{len(champions)}", f"{len(champions) / n_customers * 100:.1f}% de la base", color=theme.SUCCESS),
                    kpi_card("Revenue Champions", f"${rev_champions:,.0f}", f"{rev_champions / rev_total * 100:.1f}% del total", color=theme.SUCCESS),
                    kpi_card("At-Risk", f"{len(at_risk)}", "requiere intervención", color=theme.WARNING),
                    kpi_card("Lost", f"{len(lost)}", "candidatos reactivación", color=theme.DANGER),
                ],
            ),
            # Gráficos
            html.Div(
                style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "16px"},
                children=[
                    html.Div(
                        style={"background": theme.SURFACE, "borderRadius": "12px", "padding": "14px", "boxShadow": "0 1px 3px rgba(0,0,0,0.06)"},
                        children=[dcc.Graph(figure=_rfm_treemap(df), config={"displaylogo": False})],
                    ),
                    html.Div(
                        style={"background": theme.SURFACE, "borderRadius": "12px", "padding": "14px", "boxShadow": "0 1px 3px rgba(0,0,0,0.06)"},
                        children=[dcc.Graph(figure=_pareto_chart(df), config={"displaylogo": False})],
                    ),
                ],
            ),
            html.Div(
                style={"background": theme.SURFACE, "borderRadius": "12px", "padding": "14px", "boxShadow": "0 1px 3px rgba(0,0,0,0.06)", "marginTop": "16px"},
                children=[dcc.Graph(figure=_rfm_scatter(df), config={"displaylogo": False})],
            ),
        ],
    )
