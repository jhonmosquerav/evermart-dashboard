"""Genera CSV plano optimizado para Looker Studio (Google Sheets ingest).

Looker Studio conecta mejor con Google Sheets (<5 MB) que con CSV grandes.
Este script produce dos archivos:

- `evermart_hechos.csv` · tabla hechos granular (1 fila = 1 transacción)
- `evermart_diccionario.csv` · diccionario de campos

Estrategia: Sheets importa el CSV → Looker Studio conecta a la hoja →
plantilla con 4 páginas espejo del dashboard Dash.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = ROOT / "app" / "src" / "evermart_dashboard" / "data_bundle"

OUT_CSV = HERE / "evermart_hechos.csv"
OUT_DICT = HERE / "evermart_diccionario.csv"


def build() -> None:
    df = pd.read_parquet(DATA / "dashboard_master.parquet")

    # Columnas esenciales para Looker (reducir de 29 a 20 relevantes)
    keep = [
        "TransactionID", "TransactionDate", "Year", "Month", "MonthName", "Quarter",
        "Region", "Category", "ProductName",
        "CustomerID", "CustomerName", "RFM_Segment",
        "Quantity", "UnitPrice", "Revenue", "MarginRate", "GrossProfit",
        "FX_Regional", "RevenueLocal",
    ]
    df_export = df[keep].copy()

    # Formato de fecha ISO para Looker
    df_export["TransactionDate"] = pd.to_datetime(df_export["TransactionDate"]).dt.strftime("%Y-%m-%d")

    # Redondeos razonables
    df_export["UnitPrice"] = df_export["UnitPrice"].round(2)
    df_export["Revenue"] = df_export["Revenue"].round(2)
    df_export["GrossProfit"] = df_export["GrossProfit"].round(2)
    df_export["MarginRate"] = df_export["MarginRate"].round(3)
    df_export["FX_Regional"] = df_export["FX_Regional"].round(4)
    df_export["RevenueLocal"] = df_export["RevenueLocal"].round(2)

    df_export.to_csv(OUT_CSV, index=False, encoding="utf-8")
    print(f"Hechos: {OUT_CSV.name} · {len(df_export):,} filas · {OUT_CSV.stat().st_size/1024:.1f} KB")

    # Diccionario de campos
    dict_data = [
        ("TransactionID",   "Identificador único de transacción",               "Dimensión · texto"),
        ("TransactionDate", "Fecha de la venta (YYYY-MM-DD)",                    "Dimensión · fecha"),
        ("Year",            "Año calendario",                                    "Dimensión · número"),
        ("Month",           "Número de mes (1-12)",                              "Dimensión · número"),
        ("MonthName",       "Nombre del mes en inglés",                          "Dimensión · texto"),
        ("Quarter",         "Trimestre del año (1-4)",                           "Dimensión · número"),
        ("Region",          "Región geográfica del cliente",                     "Dimensión · texto"),
        ("Category",        "Categoría del producto",                            "Dimensión · texto"),
        ("ProductName",     "Nombre comercial del producto",                     "Dimensión · texto"),
        ("CustomerID",      "Identificador único del cliente",                   "Dimensión · texto"),
        ("CustomerName",    "Nombre del cliente",                                "Dimensión · texto"),
        ("RFM_Segment",     "Segmento RFM (Champions/Loyal/Potential/At-Risk/Lost)", "Dimensión · texto"),
        ("Quantity",        "Unidades vendidas en la transacción",               "Métrica · entero"),
        ("UnitPrice",       "Precio unitario en USD",                            "Métrica · moneda"),
        ("Revenue",         "Ingreso total de la transacción en USD",            "Métrica · moneda"),
        ("MarginRate",      "Tasa de margen bruto por categoría (benchmark)",    "Métrica · porcentaje"),
        ("GrossProfit",     "Margen bruto estimado en USD (Revenue × MarginRate)", "Métrica · moneda"),
        ("FX_Regional",     "Tipo de cambio regional vs USD (día de la venta)",  "Métrica · número"),
        ("RevenueLocal",    "Revenue convertido a moneda local",                 "Métrica · moneda"),
    ]
    pd.DataFrame(dict_data, columns=["Campo", "Descripción", "Tipo en Looker"]).to_csv(
        OUT_DICT, index=False, encoding="utf-8"
    )
    print(f"Diccionario: {OUT_DICT.name} · {len(dict_data)} campos")


if __name__ == "__main__":
    build()
