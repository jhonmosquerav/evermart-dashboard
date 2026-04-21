"""Configuración central del proyecto · rutas, constantes, supuestos declarados."""

from __future__ import annotations

from pathlib import Path

# ==========================================================================
# Rutas
# ==========================================================================
# app/src/evermart_dashboard/config.py  →  parents[3] = project root
PROJECT_ROOT = Path(__file__).resolve().parents[3]
APP_ROOT = PROJECT_ROOT / "app"

DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"
MATERIAL_RECIBIDO = PROJECT_ROOT / "material-recibido"

# Bundle empaquetado con el paquete · usado en deploys donde no existe data/ del proyecto
PACKAGE_BUNDLE = Path(__file__).resolve().parent / "data_bundle"

# Fuente 1 · CSVs Kaggle (copiados desde material-recibido/datasets/)
KAGGLE_CUSTOMERS = MATERIAL_RECIBIDO / "datasets" / "Customers.csv"
KAGGLE_PRODUCTS = MATERIAL_RECIBIDO / "datasets" / "Products.csv"
KAGGLE_TRANSACTIONS = MATERIAL_RECIBIDO / "datasets" / "Transactions.csv"

# Fuente 2 · FX Frankfurter
FX_RAW = DATA_RAW / "fx_frankfurter_2024.json"
FX_PROCESSED = DATA_PROCESSED / "fx_daily_2024.parquet"

# Fuente 3 · Reseñas sintéticas
REVIEWS_RAW = DATA_RAW / "reviews_synthetic.json"
REVIEWS_PROCESSED = DATA_PROCESSED / "reviews_top20.parquet"

# Salida maestra (consumida por la app)
MASTER_OUTPUT = DATA_PROCESSED / "dashboard_master.parquet"


def resolve_data_path(processed_path: Path) -> Path:
    """Devuelve el parquet procesado · si no existe, usa el bundle empaquetado.

    Permite que la app corra tanto en desarrollo (data/processed/*.parquet) como
    en deploy (data_bundle/*.parquet dentro del paquete).
    """
    if processed_path.exists():
        return processed_path
    fallback = PACKAGE_BUNDLE / processed_path.name
    if fallback.exists():
        return fallback
    raise FileNotFoundError(
        f"No se encontró {processed_path.name} ni en {processed_path} ni en {fallback}. "
        "Corre `uv run evermart-etl` primero."
    )

# ==========================================================================
# Supuestos declarados (visibles en informe y app)
# ==========================================================================
# Márgenes de rentabilidad por categoría · benchmarks retail e-commerce 2024
# Fuente: Shopify Commerce Trends 2024 + Deloitte Retail Outlook 2024
# Limitación: simplificación; en producción se requiere costo unitario por SKU
CATEGORY_MARGIN_RATE: dict[str, float] = {
    "Books": 0.45,
    "Clothing": 0.50,
    "Electronics": 0.18,
    "Home Decor": 0.40,
}

# Monedas por región (proxy regional)
REGION_CURRENCY: dict[str, str] = {
    "North America": "USD",   # USA mayormente
    "South America": "BRL",   # Brasil como proxy economía más grande de SA
    "Europe": "EUR",
    "Asia": "USD",            # Sin moneda única; mantenemos USD
}

# RFM · umbrales de segmentación (post-scoring)
RFM_SEGMENTS: dict[tuple[str, str, str], str] = {
    # Heurística simplificada sobre scores combinados R F M (cada uno 1-5)
    # Se aplica después del scoring; ver src/features.py
}

# ==========================================================================
# Metadata del proyecto
# ==========================================================================
PROJECT_TITLE = "Global Insights Analytics · Unidad Retail EverMart Online"
BUSINESS_QUESTION = (
    "¿Qué decisiones de inversión en inventario, marketing y retención "
    "debe priorizar EverMart Online en 2025 para sostener el liderazgo de "
    "Sudamérica, cerrar la brecha de ticket promedio en Norteamérica y "
    "capitalizar una base de clientes atípicamente distribuida "
    "(el top 20% sólo concentra 35% del revenue, lejos del Pareto clásico)?"
)
