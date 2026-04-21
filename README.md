# Global Insights Analytics · Unidad Retail EverMart Online

**Trabajo final · Visualización Avanzada de Datos C2 · Universidad de Cataluña · 2026**

Autores: Jhon Alexander Mosquera Vanegas · Jhon Alexis Santa Barrero · Jorge Andres Gualdron Garcia · Maria Alejandra Salazar Henao

---

## Pregunta de negocio

> ¿Qué decisiones de inversión en inventario, marketing y retención debe
> priorizar EverMart Online en 2025 para sostener el liderazgo en
> Sudamérica, cerrar la brecha de ticket promedio en Norteamérica, y
> capitalizar una base de clientes atípicamente distribuida (el top 20%
> concentra sólo ~35% del revenue, no el 80% del Pareto clásico)?

## Deploy · App interactiva

- **URL pública:** _completar tras conectar Render_
- **Repo GitHub:** _completar tras primer push_
- **Guía de deploy en 3 pasos:** [`DEPLOY.md`](DEPLOY.md)
- **Notebook Colab:** [`notebook/evermart_analisis.ipynb`](notebook/evermart_analisis.ipynb)
- **Looker Studio:** [`looker/README.md`](looker/README.md)

## Fuentes integradas (rúbrica: ≥3 heterogéneas)

| # | Fuente | Tipo | Volumen |
|---|--------|------|---------|
| 1 | `Customers.csv` · Kaggle | CSV estructurado | 200 clientes |
| 2 | `Products.csv` · Kaggle | CSV estructurado | 100 SKUs |
| 3 | `Transactions.csv` · Kaggle | CSV estructurado | 1 000 tx 2024 |
| 4 | **Frankfurter API (ECB)** · FX BRL/EUR/MXN vs USD 2024 | API REST pública | ~257 días |
| 5 | **Reseñas sintéticas top-20** (semilla=42, plantillas ponderadas) | JSON no estructurado | 400 reseñas |

## Estructura del proyecto

```
visualizacion-avanzada-c2-final/
├── app/                      # App Plotly Dash · entregable principal
│   ├── src/evermart_dashboard/
│   │   ├── app.py            # Entry point multi-página
│   │   ├── config.py         # Rutas, márgenes por categoría, supuestos
│   │   ├── etl.py            # Pipeline crudos → master.parquet
│   │   ├── features.py       # RFM a nivel CustomerID, CAGR
│   │   ├── data_loader.py    # Carga cacheada con fallback a bundle
│   │   ├── theme.py          # Paleta, PLOTLY_LAYOUT_BASE
│   │   ├── components/       # kpi_card
│   │   ├── pages/            # 1 home · 2 regional · 3 clientes · 4 productos · 5 macro
│   │   ├── sources/          # fx.py (Frankfurter) · reviews.py (sintético)
│   │   └── data_bundle/      # Parquets empaquetados para deploy sin ETL
│   ├── pyproject.toml        # uv · Python 3.12+
│   ├── Procfile              # gunicorn para Render
│   ├── render.yaml           # Config deploy declarativa
│   └── requirements.txt      # Fallback para runtimes sin uv
├── contracts/                # Esquemas YAML entrada y salida
├── data/                     # raw/ + processed/ (fuera de git · ver .gitignore)
├── revision/                 # Revisión crítica del material recibido
├── notebooks/                # Notebooks de exploración (opcional)
├── informe/                  # PDF final ≤10 páginas
├── presentacion/             # Video demo 5-10 min + slides
└── material-recibido/        # Entregables preliminares del equipo (.pbix, .docx)
```

## Ejecución local

### 1. Instalación

```bash
cd app
uv sync
```

### 2. ETL (opcional · los parquets ya vienen empaquetados)

```bash
uv run evermart-fx        # Descarga FX Frankfurter
uv run evermart-reviews   # Genera reseñas sintéticas
uv run evermart-etl       # Consolida dashboard_master.parquet
```

### 3. Levantar la app

```bash
uv run evermart-app
# → http://localhost:8050
```

Páginas:
- `/` · Resumen ejecutivo · KPIs + tendencia mensual
- `/regional` · Análisis regional · filtros categoría + fechas
- `/clientes` · Segmentación RFM + curva de Pareto
- `/productos` · Top 20 + sentiment analysis (fuente no estructurada)
- `/macro` · FX Frankfurter ↔ revenue (contexto cambiario)

## Deploy en Render (tier free)

1. Push del repo a GitHub (público).
2. En Render: **New → Web Service → Build and deploy from a Git repository**.
3. Configuración:
   - **Root Directory**: `areas/datalab/proyectos/visualizacion-avanzada-c2-final/app`
   - **Runtime**: Python 3
   - **Build Command**: `pip install uv && uv sync --frozen`
   - **Start Command**: `uv run gunicorn --bind 0.0.0.0:$PORT --workers 2 --timeout 120 evermart_dashboard.app:server`
4. Variables: `PYTHON_VERSION=3.12.7`, `DASH_DEBUG=false`.
5. Primer build ~3-4 min · Render asigna URL pública.

El archivo `app/render.yaml` define todo lo anterior de forma declarativa.

## Supuestos declarados

- **Márgenes por categoría** (Shopify Commerce Trends 2024, Deloitte Retail Outlook 2024):
  Books 45% · Clothing 50% · Electronics 18% · Home Decor 40%.
- **Moneda local por región**: SA→BRL, Europe→EUR, NA/Asia→USD (proxy).
- **Reseñas sintéticas**: plantillas ponderadas por rating, semilla 42 para reproducibilidad.
- **Frankfurter**: no incluye COP; se excluyó Colombia del contexto cambiario.

## Limitaciones

- Kaggle no trae costo unitario real → los márgenes son benchmarks de industria, no reales.
- Reseñas sintéticas: demuestran la *técnica* de NLP + sentiment, no reflejan opinión real.
- Ventana temporal: sólo 2024 · sin estacionalidad multi-año para CAGR robusto.

## Hallazgos críticos de la revisión al material preliminar

- 🔴 Power BI inflaba ventas **80×** · $54.8M vs $690K reales (modelo semántico roto).
- 🔴 Incumplía rúbrica de fuentes · 3 CSVs de un solo dataset Kaggle.
- 🔴 Profit ficticio = `TotalValue × 0.30` · consecuencia de diseño, no hallazgo.
- ⚠️ CustomerTier segmentaba transacciones, no clientes · no era RFM válido.
- ⚠️ Pregunta de negocio muy amplia · sin accionabilidad ni temporalidad.

Todo lo anterior se corrige en esta versión. Detalle en
[`revision/01-revision-critica.md`](revision/01-revision-critica.md).

## Estado

- [x] Revisión crítica + plan de acción
- [x] Contratos YAML por fuente
- [x] ETL con merge limpio + márgenes por categoría + RFM a nivel cliente
- [x] Reseñas sintéticas (fuente no estructurada)
- [x] Ingesta Frankfurter API
- [x] App Plotly Dash con 5 páginas interactivas
- [x] Archivos de deploy (Procfile, render.yaml, runtime.txt, requirements.txt)
- [ ] Deploy en Render con URL pública
- [ ] Power BI v2 (vista ejecutiva complementaria)
- [ ] Informe PDF ≤10 páginas
- [ ] Video demo 5-10 min
- [ ] Repositorio público de entrega
