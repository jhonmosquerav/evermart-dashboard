# EverMart Dashboard · app Plotly Dash

App interactiva multi-página del Trabajo Final Visualización Avanzada de
Datos C2 (Universidad de Cataluña, 2026) · caso EverMart Online.

## Autores
- Jhon Alexander Mosquera Vanegas
- Jhon Alexis Santa Barrero
- Jorge Andres Gualdron Garcia
- Maria Alejandra Salazar Henao

## Arranque rápido (desarrollo)
```bash
cd app
uv sync
uv run evermart-app         # http://127.0.0.1:8050
```

## Desktop (Windows .exe autoejecutable)
```bash
uv run python build-desktop.py
# → dist/EverMart.exe (~75 MB, onefile)
```
Doble-click al .exe abre consola + navegador en `http://127.0.0.1:<puerto-libre>`.
Para apagar: cerrar ventana de consola o Ctrl+C.

## Deploy (Render.com)
Ver `render.yaml`. Comando de producción:
```bash
gunicorn --bind 0.0.0.0:$PORT --workers 2 --timeout 120 evermart_dashboard.app:server
```

## Estructura
```
app/
├── src/evermart_dashboard/
│   ├── app.py              # Dash app + pages registry + layout base
│   ├── launcher.py         # Entry point desktop (puerto libre + webbrowser)
│   ├── data_loader.py      # Carga parquets (bundle > data/processed)
│   ├── etl.py              # Pipeline raw → processed → dashboard_master
│   ├── features.py         # Feature engineering (RFM, cohortes, margenes)
│   ├── theme.py            # Paleta + layout base Plotly
│   ├── components.py       # KPI cards reusables
│   ├── config.py           # Constantes (categorías, regiones, fx base)
│   ├── pages/              # 5 páginas Dash
│   │   ├── home.py         # Overview + KPIs ejecutivos
│   │   ├── regional.py     # Revenue por región + ticket promedio
│   │   ├── customers.py    # RFM + Pareto
│   │   ├── products.py     # Top 20 + sentiment reseñas
│   │   └── macro.py        # FX BRL/EUR/MXN
│   ├── sources/            # Loaders de fuentes externas (FX, reviews)
│   └── data_bundle/        # Parquets embebidos (fallback offline)
├── EverMart.spec           # PyInstaller spec (onefile · Windows)
├── build-desktop.py        # Wrapper del build
├── pyproject.toml          # uv + scripts
├── render.yaml             # Render Blueprint
├── Procfile                # Heroku-compatible
├── requirements.txt        # Para entornos sin uv
└── runtime.txt             # python-3.12.7
```

## Scripts declarados
| Comando | Qué hace |
|---|---|
| `uv run evermart-app` | Sirve Dash en `127.0.0.1:8050` (dev) |
| `uv run evermart-desktop` | Launcher con puerto libre + navegador |
| `uv run evermart-etl` | Reconstruye `data/processed/dashboard_master.parquet` |
| `uv run evermart-fx` | Baja FX diaria 2024 de Frankfurter |
| `uv run evermart-reviews` | Genera 400 reseñas sintéticas (seed=42) |

## Stack
Python 3.12 · Dash 2.18 · Plotly 5.24 · Pandas 2.2 · PyArrow 17 ·
uv · PyInstaller 6.19 · Gunicorn 23.

## Limitaciones
- Márgenes = benchmarks de industria (Shopify 2024, Deloitte 2024), no costos reales.
- Reseñas sintéticas seed=42: demuestran técnica, no opinión real.
- Ventana 2024 sola.
- Base modesta: 199 clientes activos · 1000 transacciones.
