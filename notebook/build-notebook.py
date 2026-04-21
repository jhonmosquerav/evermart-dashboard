"""Genera evermart_analisis.ipynb compatible con Google Colab.

El notebook es artefacto narrativo complementario a la app Dash.
Carga datos desde GitHub raw (cuando el repo esté publicado) o desde
archivos subidos manualmente en Colab como fallback.
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "evermart_analisis.ipynb"


def md(text: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in text.splitlines()],
    }


def code(lines: list[str]) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in lines],
    }


cells: list[dict] = []

# ── Portada ────────────────────────────────────────────────────────
cells.append(md("""# EverMart Online · Análisis Integrado

**Trabajo Final · Visualización Avanzada de Datos C2 · Universidad de Cataluña · 2026**

**Autores:** Jhon Alexander Mosquera Vanegas · Jhon Alexis Santa Barrero · Jorge Andres Gualdron Garcia · Maria Alejandra Salazar Henao

---

## Contexto

Global Insights Analytics opera cuatro unidades de negocio: retail, educación, salud y transporte. Este notebook se enfoca en **EverMart Online**, la unidad retail de e-commerce B2C con presencia en Sudamérica, Europa, Norteamérica y Asia durante 2024.

## Pregunta de negocio

¿Qué decisiones de inversión en inventario, marketing y retención debe priorizar EverMart Online en 2025 para sostener el liderazgo de Sudamérica, cerrar la brecha de ticket en Norteamérica y capitalizar una base de clientes atípicamente distribuida (donde el 20/80 clásico no se cumple)?

## Alcance del notebook

Este cuaderno integra **5 fuentes heterogéneas** (3 CSV de Kaggle, API Frankfurter del BCE y corpus sintético de reseñas) y reproduce las visualizaciones clave del dashboard Plotly Dash desplegado en paralelo. Para la versión interactiva completa con filtros en vivo, ver la URL de la app al final del notebook."""))

# ── Setup ─────────────────────────────────────────────────────────
cells.append(md("""## 1. Setup e instalación

Instalamos las dependencias mínimas y configuramos el estilo visual."""))

cells.append(code([
    "# Colab trae la mayoría preinstaladas; forzamos plotly actual",
    "!pip install -q plotly==5.24 pandas pyarrow",
]))

cells.append(code([
    "import pandas as pd",
    "import numpy as np",
    "import plotly.express as px",
    "import plotly.graph_objects as go",
    "from plotly.subplots import make_subplots",
    "",
    "pd.set_option('display.max_columns', 30)",
    "pd.set_option('display.width', 160)",
    "",
    "# Paleta corporativa (consistente con el dashboard Dash)",
    "PRIMARY = '#1f4e79'",
    "SECONDARY = '#2e75b6'",
    "ACCENT = '#f5b041'",
    "SUCCESS = '#27ae60'",
    "WARNING = '#e67e22'",
    "DANGER = '#c0392b'",
    "",
    "REGION_COLORS = {",
    "    'South America': '#1f4e79',",
    "    'Europe': '#2e75b6',",
    "    'North America': '#f5b041',",
    "    'Asia': '#8e44ad',",
    "}",
    "",
    "RFM_COLORS = {",
    "    'Champions': '#27ae60',",
    "    'Loyal': '#2e75b6',",
    "    'Potential': '#f5b041',",
    "    'At-Risk': '#e67e22',",
    "    'Lost': '#7f8c8d',",
    "}",
    "",
    "LAYOUT_BASE = dict(",
    "    font=dict(family='Inter, system-ui, sans-serif', color='#1a202c'),",
    "    paper_bgcolor='#ffffff',",
    "    plot_bgcolor='#ffffff',",
    "    margin=dict(l=48, r=24, t=56, b=48),",
    "    hoverlabel=dict(bgcolor='#ffffff', bordercolor=PRIMARY),",
    ")",
]))

# ── Carga de datos ────────────────────────────────────────────────
cells.append(md("""## 2. Carga de las 5 fuentes integradas

Dos rutas disponibles:

1. **Desde GitHub raw** (automático si el repo está publicado). Reemplaza `REPO_BASE` con la URL del repo.
2. **Upload manual en Colab** (fallback): usa el panel izquierdo → carpeta → 📁 "Upload". Sube los 3 archivos `.parquet` de la carpeta `dataset/` del repo.

El dataset final `dashboard_master.parquet` trae 1000 transacciones enriquecidas con márgenes por categoría, segmentación RFM a nivel cliente, tipo de cambio diario del BCE y sentiment score de reseñas."""))

cells.append(code([
    "from pathlib import Path",
    "",
    "# OPCIÓN A: reemplazar con el repo público cuando esté disponible",
    "REPO_BASE = 'https://raw.githubusercontent.com/jhonmosquerav/evermart-dashboard/main/dataset'",
    "",
    "def try_load(fname: str) -> pd.DataFrame:",
    "    local = Path(fname)",
    "    if local.exists():",
    "        return pd.read_parquet(local)",
    "    try:",
    "        return pd.read_parquet(f'{REPO_BASE}/{fname}')",
    "    except Exception as e:",
    "        raise FileNotFoundError(",
    "            f'No se pudo cargar {fname}. Sube el archivo manualmente en el panel izquierdo de Colab '",
    "            f'o configura REPO_BASE con una URL pública válida. Error: {e}'",
    "        )",
    "",
    "df = try_load('dashboard_master.parquet')",
    "fx = try_load('fx_daily_2024.parquet')",
    "reviews = try_load('reviews_top20.parquet')",
    "",
    "print(f'✓ dashboard_master: {df.shape[0]} transacciones · {df.shape[1]} columnas')",
    "print(f'✓ fx_daily_2024:   {fx.shape[0]} días · tipos de cambio BRL/EUR/MXN')",
    "print(f'✓ reviews_top20:   {reviews.shape[0]} reseñas sintéticas (seed=42)')",
]))

cells.append(md("""### Schema del dataset consolidado

29 columnas incluyendo las dimensiones canónicas (cliente, producto, región, tiempo) y las variables derivadas (margen, RFM, FX regional)."""))

cells.append(code([
    "df.dtypes.rename('dtype').to_frame()",
]))

# ── KPIs ──────────────────────────────────────────────────────────
cells.append(md("""## 3. KPIs ejecutivos

Primer corte cuantitativo del año. Usamos margen bruto ponderado por categoría (benchmarks Shopify 2024 + Deloitte 2024) porque el dataset no trae costos reales. Es un supuesto explícito."""))

cells.append(code([
    "revenue_total = df['Revenue'].sum()",
    "margen_total = df['GrossProfit'].sum()",
    "tasa_margen = margen_total / revenue_total",
    "clientes_activos = df['CustomerID'].nunique()",
    "ticket_promedio = df.groupby('CustomerID')['Revenue'].sum().mean()",
    "",
    "print(f'Revenue 2024:           USD {revenue_total:>12,.2f}')",
    "print(f'Margen bruto 2024:      USD {margen_total:>12,.2f}')",
    "print(f'Tasa margen ponderada:      {tasa_margen:>7.1%}')",
    "print(f'Clientes activos:            {clientes_activos:>7,}')",
    "print(f'Ticket promedio cliente: USD {ticket_promedio:>12,.2f}')",
]))

# ── Visualización 1: Revenue mensual ──────────────────────────────
cells.append(md("""## 4. Visualización 1 · Evolución mensual del revenue

Identifica estacionalidad intra-anual. Julio es el pico (USD 71k) y noviembre el valle."""))

cells.append(code([
    "monthly = (df.groupby(['Year', 'Month', 'MonthName'], as_index=False)",
    "             .agg(Revenue=('Revenue', 'sum'),",
    "                  Transacciones=('TransactionID', 'nunique'))",
    "             .sort_values(['Year', 'Month']))",
    "",
    "fig = go.Figure()",
    "fig.add_trace(go.Scatter(",
    "    x=monthly['MonthName'], y=monthly['Revenue'],",
    "    mode='lines+markers', line=dict(color=PRIMARY, width=3),",
    "    marker=dict(size=10, color=ACCENT, line=dict(color=PRIMARY, width=2)),",
    "    name='Revenue', fill='tozeroy', fillcolor='rgba(31,78,121,0.08)',",
    "))",
    "fig.update_layout(**LAYOUT_BASE, title='Revenue mensual · EverMart Online 2024',",
    "                  yaxis_title='USD', xaxis_title='Mes', height=420)",
    "fig.show()",
]))

# ── Visualización 2: Revenue por región ───────────────────────────
cells.append(md("""## 5. Visualización 2 · Contribución regional y brecha de ticket

Sudamérica lidera con 32% del revenue. Norteamérica tiene el ticket promedio más bajo — brecha materializable con rebalanceo de mix."""))

cells.append(code([
    "regional = (df.groupby('Region', as_index=False)",
    "              .agg(Revenue=('Revenue', 'sum'),",
    "                   Transacciones=('TransactionID', 'nunique'),",
    "                   Clientes=('CustomerID', 'nunique'))",
    "              .sort_values('Revenue', ascending=False))",
    "regional['Ticket'] = regional['Revenue'] / regional['Clientes']",
    "regional['Share'] = regional['Revenue'] / regional['Revenue'].sum()",
    "",
    "fig = make_subplots(rows=1, cols=2, subplot_titles=('Revenue por región', 'Ticket promedio por cliente'))",
    "fig.add_trace(go.Bar(x=regional['Region'], y=regional['Revenue'],",
    "                     marker_color=[REGION_COLORS[r] for r in regional['Region']],",
    "                     text=[f'{s:.0%}' for s in regional['Share']], textposition='outside',",
    "                     name='Revenue'), row=1, col=1)",
    "fig.add_trace(go.Bar(x=regional['Region'], y=regional['Ticket'],",
    "                     marker_color=[REGION_COLORS[r] for r in regional['Region']],",
    "                     text=[f'USD {t:,.0f}' for t in regional['Ticket']], textposition='outside',",
    "                     name='Ticket', showlegend=False), row=1, col=2)",
    "fig.update_layout(**LAYOUT_BASE, height=460, showlegend=False)",
    "fig.show()",
    "",
    "regional[['Region', 'Revenue', 'Clientes', 'Ticket', 'Share']].round(2)",
]))

# ── Visualización 3: RFM + Pareto ─────────────────────────────────
cells.append(md("""## 6. Visualización 3 · Segmentación RFM y curva de Pareto

**Hallazgo central corregido:** la base NO cumple Pareto 20/80. El top 20% de clientes concentra sólo ~35% del revenue. Para llegar al 80% hace falta el 60.8% de la base. Implicación directa: la retención generalista pesa más que blindar al VIP aislado."""))

cells.append(code([
    "rfm = (df.groupby(['CustomerID', 'RFM_Segment'], as_index=False)",
    "         .agg(Revenue=('Revenue', 'sum'))",
    "         .sort_values('Revenue', ascending=False))",
    "segmentos = (rfm.groupby('RFM_Segment', as_index=False)",
    "                .agg(Clientes=('CustomerID', 'nunique'), Revenue=('Revenue', 'sum'))",
    "                .sort_values('Revenue', ascending=False))",
    "",
    "fig = px.bar(segmentos, x='RFM_Segment', y='Clientes', color='RFM_Segment',",
    "             color_discrete_map=RFM_COLORS, text='Clientes',",
    "             title='Distribución de clientes por segmento RFM')",
    "fig.update_traces(textposition='outside')",
    "fig.update_layout(**LAYOUT_BASE, showlegend=False, height=420, yaxis_title='Clientes',",
    "                  xaxis_title='')",
    "fig.show()",
    "",
    "segmentos",
]))

cells.append(code([
    "# Pareto · ¿cuánto revenue concentra cada tramo de la base?",
    "rfm_sorted = rfm.sort_values('Revenue', ascending=False).reset_index(drop=True)",
    "rfm_sorted['CumRevenue'] = rfm_sorted['Revenue'].cumsum()",
    "rfm_sorted['CumShare'] = rfm_sorted['CumRevenue'] / rfm_sorted['Revenue'].sum()",
    "rfm_sorted['CustomerPct'] = (rfm_sorted.index + 1) / len(rfm_sorted)",
    "",
    "top20_share = rfm_sorted.loc[rfm_sorted['CustomerPct'] <= 0.20, 'CumShare'].max()",
    "pct_for_80 = rfm_sorted.loc[rfm_sorted['CumShare'] >= 0.80, 'CustomerPct'].min()",
    "",
    "fig = go.Figure()",
    "fig.add_trace(go.Scatter(x=rfm_sorted['CustomerPct'], y=rfm_sorted['CumShare'],",
    "                         mode='lines', line=dict(color=PRIMARY, width=3),",
    "                         fill='tozeroy', fillcolor='rgba(31,78,121,0.08)',",
    "                         name='Curva real'))",
    "fig.add_trace(go.Scatter(x=[0, 0.20, 1], y=[0, 0.80, 1], mode='lines',",
    "                         line=dict(color=DANGER, dash='dash', width=2),",
    "                         name='Pareto ideal 20/80'))",
    "fig.add_vline(x=0.20, line_dash='dot', line_color=ACCENT)",
    "fig.add_annotation(x=0.20, y=top20_share, text=f'Top 20% = {top20_share:.0%} revenue',",
    "                   showarrow=True, arrowhead=2, ax=60, ay=-30, bgcolor='white')",
    "fig.update_layout(**LAYOUT_BASE, title='Curva de Pareto · clientes vs. revenue',",
    "                  xaxis=dict(tickformat='.0%', title='% acumulado de clientes'),",
    "                  yaxis=dict(tickformat='.0%', title='% acumulado de revenue'),",
    "                  height=460)",
    "fig.show()",
    "",
    "print(f'Top 20% concentra: {top20_share:.1%} del revenue (Pareto ideal: 80%)')",
    "print(f'Para alcanzar 80% del revenue hace falta: {pct_for_80:.1%} de la base')",
]))

# ── Visualización 4: productos + sentiment ────────────────────────
cells.append(md("""## 7. Visualización 4 · Top 20 productos + sentiment de reseñas

Scatter entre revenue del producto y rating promedio. La correlación es débil: los productos mejor calificados no siempre son los de mayor revenue — contradice la intuición típica."""))

cells.append(code([
    "prod_rev = (df.groupby(['ProductID', 'ProductName', 'Category'], as_index=False)",
    "              .agg(Revenue=('Revenue', 'sum'), Unidades=('Quantity', 'sum')))",
    "top20 = prod_rev.nlargest(20, 'Revenue').copy()",
    "",
    "rev_agg = (reviews.rename(columns={'product_id': 'ProductID'})",
    "                  .groupby('ProductID', as_index=False)",
    "                  .agg(Rating=('rating', 'mean'), Resenas=('review_id', 'nunique')))",
    "top20 = top20.merge(rev_agg, on='ProductID', how='left')",
    "",
    "CATEGORY_COLORS = {'Books': '#2e75b6', 'Clothing': '#e74c3c',",
    "                   'Electronics': '#1f4e79', 'Home Decor': '#f5b041'}",
    "",
    "fig = px.scatter(top20, x='Rating', y='Revenue', size='Unidades', color='Category',",
    "                 color_discrete_map=CATEGORY_COLORS, hover_data=['ProductName'],",
    "                 title='Top 20 productos · revenue vs. rating promedio')",
    "fig.update_layout(**LAYOUT_BASE, height=480,",
    "                  xaxis_title='Rating promedio (1-5)', yaxis_title='Revenue (USD)')",
    "fig.show()",
    "",
    "top20[['ProductName', 'Category', 'Revenue', 'Rating', 'Resenas']].round(2)",
]))

# ── Visualización 5: FX macro ─────────────────────────────────────
cells.append(md("""## 8. Visualización 5 · Contexto macro · volatilidad cambiaria

El real brasileño cerró 2024 con 29.5% de volatilidad anualizada. Dado que Sudamérica es el 32% del revenue, esto es **exposición material** que justifica hedge trimestral."""))

cells.append(code([
    "fx_long = fx.melt(id_vars=['date'], value_vars=['BRL', 'EUR', 'MXN'],",
    "                  var_name='Moneda', value_name='FX_USD')",
    "fx_long['date'] = pd.to_datetime(fx_long['date'])",
    "",
    "fig = px.line(fx_long, x='date', y='FX_USD', color='Moneda',",
    "              title='Tipo de cambio diario vs. USD · 2024',",
    "              color_discrete_map={'BRL': SUCCESS, 'EUR': PRIMARY, 'MXN': WARNING})",
    "fig.update_layout(**LAYOUT_BASE, height=420, xaxis_title='', yaxis_title='Unidades por USD')",
    "fig.show()",
    "",
    "vol = (fx[['BRL', 'EUR', 'MXN']].pct_change().std() * (252 ** 0.5) * 100).round(2)",
    "print('Volatilidad anualizada 2024 (%):')",
    "print(vol.to_string())",
]))

# ── Recomendaciones ───────────────────────────────────────────────
cells.append(md("""## 9. Hallazgos y recomendaciones 2025

| # | Acción | Justificación cuantitativa |
|---|--------|----------------------------|
| 1 | Blindar liderazgo Sudamericano con hedge cambiario | Volatilidad BRL 29.5% sobre 32% del revenue = exposición material |
| 2 | Cerrar brecha Norteamericana rebalanceando mix | Ticket USD 98 bajo el promedio; márgenes Books/Clothing 45-50% |
| 3 | Migrar de estrategia VIP a retención generalista | Top 20% sólo concentra 35% del revenue (no 80%) |
| 4 | Campaña winback a los 67 clientes Lost | Recuperación parcial puede mover 1-2 puntos de top line |
| 5 | Gestionar Electronics con lógica de volumen | Margen 18% no deja espacio a descuentos agresivos |

## 10. Limitaciones explícitas

- Los márgenes son benchmarks de industria (Shopify 2024, Deloitte 2024), no costos reales.
- El corpus de reseñas es sintético (seed=42): demuestra la técnica de sentiment, no la opinión real del cliente.
- La ventana es sólo 2024: no hay validación multi-año de la estacionalidad.
- Base modesta: 199 clientes activos y 1000 transacciones. Los hallazgos son direccionales, no concluyentes.

## 11. Dashboard interactivo

Para la versión con filtros en vivo, segmentadores cruzados y 5 páginas de navegación:

**App Plotly Dash:** _URL Render pendiente de deploy_

**Código fuente reproducible:**

```bash
cd app
uv sync
uv run evermart-app      # levanta en http://localhost:8050
```

---

*Trabajo Final · Visualización Avanzada de Datos C2 · Universidad de Cataluña · 2026*"""))


notebook = {
    "cells": cells,
    "metadata": {
        "colab": {"provenance": [], "toc_visible": True},
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.12"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}


if __name__ == "__main__":
    OUT.write_text(json.dumps(notebook, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Notebook: {OUT}")
    print(f"Celdas: {len(cells)} ({sum(1 for c in cells if c['cell_type']=='code')} código, {sum(1 for c in cells if c['cell_type']=='markdown')} markdown)")
    print(f"Tamaño: {OUT.stat().st_size / 1024:.1f} KB")
