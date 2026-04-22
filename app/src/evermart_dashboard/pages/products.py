"""Página 4 · Productos · top revenue + análisis de sentimiento (fuente 3 no estructurada)."""

from __future__ import annotations

import dash
import plotly.express as px
import plotly.graph_objects as go
from dash import dcc, html

from evermart_dashboard import theme
from evermart_dashboard.components import kpi_card
from evermart_dashboard.data_loader import load_master, load_reviews

dash.register_page(__name__, path="/productos", name="Productos", order=4)


def _top_products_bar(df):
    # Agrupar por ProductName (no por ID): dos SKUs con igual nombre colapsan
    # en el eje Y categórico de Plotly y muestran barra sumada con texto de una
    # sola fila → inconsistencia visual. Sumamos antes para evitar el glitch.
    agg = (
        df.groupby("ProductName", observed=True)
        .agg(
            Revenue=("Revenue", "sum"),
            N_tx=("TransactionID", "count"),
            Profit=("GrossProfit", "sum"),
            Category=("Category", lambda s: s.mode().iat[0] if not s.mode().empty else s.iat[0]),
        )
        .reset_index()
        .sort_values("Revenue", ascending=True)
        .tail(20)
    )
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=agg["ProductName"],
            x=agg["Revenue"],
            orientation="h",
            marker={"color": [theme.CATEGORY_COLORS[c] for c in agg["Category"]]},
            text=[f"${v:,.0f}" for v in agg["Revenue"]],
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Revenue: $%{x:,.0f}<br>Tx: %{customdata[0]}<br>Profit: $%{customdata[1]:,.0f}<extra></extra>",
            customdata=agg[["N_tx", "Profit"]].values,
        )
    )
    fig.update_layout(
        **theme.PLOTLY_LAYOUT_BASE,
        title="Top 20 productos por Revenue",
        xaxis_title="Revenue (USD)",
        yaxis_title="",
        height=560,
        showlegend=False,
    )
    return fig


def _sentiment_pie(reviews):
    if reviews.empty:
        return go.Figure().add_annotation(text="Sin datos de reseñas", showarrow=False)
    agg = reviews.groupby("sentiment").size().reset_index(name="n")
    fig = px.pie(
        agg,
        values="n",
        names="sentiment",
        color="sentiment",
        color_discrete_map=theme.SENTIMENT_COLORS,
        hole=0.45,
    )
    fig.update_traces(textinfo="percent+label", textfont_size=13)
    fig.update_layout(**theme.PLOTLY_LAYOUT_BASE, title="Sentimiento global de reseñas", height=340)
    return fig


def _sentiment_by_category(reviews, master):
    if reviews.empty:
        return go.Figure().add_annotation(text="Sin datos de reseñas", showarrow=False)
    # Enriquecer con categoría
    product_cat = master[["ProductID", "Category"]].drop_duplicates()
    df = reviews.merge(product_cat, left_on="product_id", right_on="ProductID", how="left")
    agg = df.groupby(["Category", "sentiment"]).size().reset_index(name="n")
    fig = px.bar(
        agg,
        x="Category",
        y="n",
        color="sentiment",
        color_discrete_map=theme.SENTIMENT_COLORS,
        barmode="stack",
    )
    fig.update_layout(
        **theme.PLOTLY_LAYOUT_BASE,
        title="Distribución de sentimiento por categoría",
        xaxis_title="",
        yaxis_title="Número de reseñas",
        height=340,
        legend={"orientation": "h", "y": -0.2},
    )
    return fig


def _sentiment_vs_revenue(reviews, master):
    if reviews.empty:
        return go.Figure().add_annotation(text="Sin datos de reseñas", showarrow=False)
    product_rev = (
        master.groupby(["ProductID", "ProductName", "Category"], observed=True)["Revenue"].sum().reset_index()
    )
    rev_avg = reviews.groupby("product_id")["rating"].mean().reset_index().rename(columns={"rating": "avg_rating"})
    df = product_rev.merge(rev_avg, left_on="ProductID", right_on="product_id", how="inner")

    fig = px.scatter(
        df,
        x="avg_rating",
        y="Revenue",
        color="Category",
        color_discrete_map=theme.CATEGORY_COLORS,
        hover_name="ProductName",
        size="Revenue",
        size_max=36,
    )
    fig.update_layout(
        **theme.PLOTLY_LAYOUT_BASE,
        title="¿Los productos top tienen buena calificación? (Rating vs Revenue)",
        xaxis_title="Rating promedio (1-5)",
        yaxis_title="Revenue total (USD)",
        height=380,
        legend={"orientation": "h", "y": -0.18},
    )
    return fig


def layout():
    df = load_master()
    reviews = load_reviews()

    n_products = df["ProductID"].nunique()
    top_product = df.groupby("ProductName", observed=True)["Revenue"].sum().idxmax()
    top_rev = df.groupby("ProductName", observed=True)["Revenue"].sum().max()

    avg_rating = reviews["rating"].mean() if not reviews.empty else 0
    pct_positive = (reviews["sentiment"] == "positive").mean() * 100 if not reviews.empty else 0

    return html.Div(
        style={"padding": "24px 32px"},
        children=[
            html.H2("Productos · top revenue + sentimiento", style={"color": theme.PRIMARY}),
            html.Div(
                "Integración de fuente no estructurada · 400 reseñas sintéticas de los top 20 productos, "
                "con sentiment derivado del rating. Cumple requisito de heterogeneidad de fuentes.",
                style={"color": theme.MUTED, "marginBottom": "20px", "fontSize": "13px"},
            ),
            # KPIs
            html.Div(
                style={"display": "flex", "gap": "14px", "flexWrap": "wrap", "marginBottom": "18px"},
                children=[
                    kpi_card("Productos en catálogo", f"{n_products}", "SKUs activos"),
                    kpi_card("Top producto", str(top_product)[:24] + "…" if len(str(top_product)) > 24 else str(top_product), f"${top_rev:,.0f}"),
                    kpi_card("Rating promedio", f"{avg_rating:.2f}/5", "400 reseñas top 20", color=theme.ACCENT),
                    kpi_card("% sentiment positivo", f"{pct_positive:.1f}%", "satisfacción declarada", color=theme.SUCCESS),
                ],
            ),
            # Top productos
            html.Div(
                style={"background": theme.SURFACE, "borderRadius": "12px", "padding": "14px", "boxShadow": "0 1px 3px rgba(0,0,0,0.06)", "marginBottom": "16px"},
                children=[dcc.Graph(figure=_top_products_bar(df), config={"displaylogo": False})],
            ),
            # Sentiment
            html.Div(
                style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "16px"},
                children=[
                    html.Div(
                        style={"background": theme.SURFACE, "borderRadius": "12px", "padding": "14px", "boxShadow": "0 1px 3px rgba(0,0,0,0.06)"},
                        children=[dcc.Graph(figure=_sentiment_pie(reviews), config={"displaylogo": False})],
                    ),
                    html.Div(
                        style={"background": theme.SURFACE, "borderRadius": "12px", "padding": "14px", "boxShadow": "0 1px 3px rgba(0,0,0,0.06)"},
                        children=[dcc.Graph(figure=_sentiment_by_category(reviews, df), config={"displaylogo": False})],
                    ),
                ],
            ),
            html.Div(
                style={"background": theme.SURFACE, "borderRadius": "12px", "padding": "14px", "boxShadow": "0 1px 3px rgba(0,0,0,0.06)", "marginTop": "16px"},
                children=[dcc.Graph(figure=_sentiment_vs_revenue(reviews, df), config={"displaylogo": False})],
            ),
        ],
    )
