"""ETL corregido · fusión de las 5 fuentes en dashboard_master.parquet.

Corrige los errores del notebook original:
- Elimina columnas Price_x / Price_y residuales (merge sucio)
- Márgenes por categoría (no fijo 30%) con fuente declarada
- CustomerTier/RFM a nivel CustomerID (no por transacción)
- Sin supuesto IsNewProduct basado en marca (arbitrario)
- CAGR correcto en lugar de promedio de pct_change
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from evermart_dashboard import config
from evermart_dashboard.features import compute_rfm


def load_kaggle_sources() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Cargar las 3 tablas Kaggle con tipos correctos."""
    customers = pd.read_csv(
        config.KAGGLE_CUSTOMERS,
        parse_dates=["SignupDate"],
        encoding="utf-8",
    )
    products = pd.read_csv(config.KAGGLE_PRODUCTS, encoding="utf-8")
    transactions = pd.read_csv(
        config.KAGGLE_TRANSACTIONS,
        parse_dates=["TransactionDate"],
        encoding="utf-8",
    )
    return customers, products, transactions


def validate_sources(
    customers: pd.DataFrame,
    products: pd.DataFrame,
    transactions: pd.DataFrame,
) -> None:
    """Validar integridad de las fuentes antes del merge. Falla fuerte si algo no cuadra."""
    assert customers["CustomerID"].is_unique, "CustomerID duplicados"
    assert products["ProductID"].is_unique, "ProductID duplicados"
    assert transactions["TransactionID"].is_unique, "TransactionID duplicados"

    prod_orphans = transactions[~transactions["ProductID"].isin(products["ProductID"])]
    cust_orphans = transactions[~transactions["CustomerID"].isin(customers["CustomerID"])]
    assert len(prod_orphans) == 0, f"{len(prod_orphans)} transacciones con producto huérfano"
    assert len(cust_orphans) == 0, f"{len(cust_orphans)} transacciones con cliente huérfano"

    # Regla de negocio: TotalValue ≈ Quantity × Price (tolerancia 0.01)
    calc = (transactions["Quantity"] * transactions["Price"]).round(2)
    diff = (calc - transactions["TotalValue"]).abs()
    assert (diff <= 0.02).all(), f"TotalValue ≠ Quantity×Price en {(diff > 0.02).sum()} filas"


def merge_clean(
    customers: pd.DataFrame,
    products: pd.DataFrame,
    transactions: pd.DataFrame,
) -> pd.DataFrame:
    """Merge limpio · sin Price_x / Price_y.

    Renombra Price en transactions a UnitPrice antes del merge para evitar colisión.
    Product.Price se descarta (UnitPrice de la transacción es la fuente de verdad
    porque refleja el precio efectivamente pagado).
    """
    tx = transactions.rename(columns={"Price": "UnitPrice"})
    prod = products.drop(columns=["Price"])  # descartamos catalog price
    df = tx.merge(prod, on="ProductID", how="left").merge(customers, on="CustomerID", how="left")

    # Renombrar TotalValue → Revenue (claridad semántica)
    df = df.rename(columns={"TotalValue": "Revenue"})
    return df


def add_time_dimensions(df: pd.DataFrame) -> pd.DataFrame:
    """Crear dimensiones temporales estándar."""
    td = df["TransactionDate"]
    df["Year"] = td.dt.year
    df["Month"] = td.dt.month
    df["MonthName"] = td.dt.month_name()
    df["Quarter"] = td.dt.quarter
    df["DayOfWeek"] = td.dt.day_name()
    df["CustomerTenureDays"] = (td - df["SignupDate"]).dt.days.clip(lower=0)
    return df


def add_profitability(df: pd.DataFrame) -> pd.DataFrame:
    """Agregar GrossProfit con márgenes por categoría (supuesto declarado).

    Fuente de las tasas: Shopify Commerce Trends 2024 + Deloitte Retail Outlook 2024.
    Esta es una simplificación; en producción se requiere costo unitario por SKU.
    """
    df["MarginRate"] = df["Category"].map(config.CATEGORY_MARGIN_RATE)
    df["GrossProfit"] = (df["Revenue"] * df["MarginRate"]).round(2)
    return df


def attach_rfm(df: pd.DataFrame) -> pd.DataFrame:
    """Agregar segmentación RFM a NIVEL CLIENTE (no transacción).

    Cada cliente recibe UN solo RFM_Segment. Se aplica a todas sus transacciones.
    """
    rfm = compute_rfm(df)
    return df.merge(rfm, on="CustomerID", how="left")


def attach_fx(df: pd.DataFrame) -> pd.DataFrame:
    """Agregar contexto FX por fecha de transacción si el archivo existe.

    Frankfurter API devuelve BRL, EUR, MXN (no COP, no está en ECB).
    Mapeo regional: SA → BRL, Europe → EUR, NA → MXN, Asia → USD (sin conversión).
    """
    if not config.FX_PROCESSED.exists():
        df["FX_BRL_USD"] = np.nan
        df["FX_EUR_USD"] = np.nan
        df["FX_MXN_USD"] = np.nan
        df["FX_Regional"] = np.nan
        df["RevenueLocal"] = np.nan
        return df

    fx = pd.read_parquet(config.FX_PROCESSED)
    fx["date"] = pd.to_datetime(fx["date"]).dt.date
    df["date_only"] = df["TransactionDate"].dt.date

    df = df.merge(
        fx[["date", "BRL", "EUR", "MXN"]],
        left_on="date_only",
        right_on="date",
        how="left",
    )
    df = df.rename(columns={"BRL": "FX_BRL_USD", "EUR": "FX_EUR_USD", "MXN": "FX_MXN_USD"})

    region_to_fx = {
        "South America": "FX_BRL_USD",
        "Europe": "FX_EUR_USD",
        "North America": "FX_MXN_USD",
        "Asia": None,  # sin conversión
    }
    df["FX_Regional"] = df.apply(
        lambda r: r[region_to_fx[r["Region"]]] if region_to_fx[r["Region"]] else 1.0,
        axis=1,
    )
    df["RevenueLocal"] = df["Revenue"] * df["FX_Regional"]
    df = df.drop(columns=["date", "date_only"])
    return df


def validate_output(df: pd.DataFrame) -> None:
    """Validar que el dataset master cumple el contrato."""
    assert df["TransactionID"].is_unique, "TransactionID duplicado en master"
    assert "Price_x" not in df.columns, "Price_x residual (merge sucio)"
    assert "Price_y" not in df.columns, "Price_y residual (merge sucio)"
    assert df["RFM_Segment"].notna().all(), "RFM_Segment con nulos"

    # RFM_Segment único por cliente
    segments_per_customer = df.groupby("CustomerID")["RFM_Segment"].nunique()
    assert (segments_per_customer == 1).all(), "Un cliente tiene múltiples RFM_Segment"

    # GrossProfit = Revenue × MarginRate
    calc = (df["Revenue"] * df["MarginRate"]).round(2)
    diff = (calc - df["GrossProfit"]).abs()
    assert (diff <= 0.02).all(), "GrossProfit ≠ Revenue × MarginRate"


def print_summary(df: pd.DataFrame) -> None:
    """Imprimir resumen de cifras clave · validación manual vs Power BI."""
    print("=" * 72)
    print("DATASET MASTER · RESUMEN DE CIFRAS")
    print("=" * 72)
    print(f"Transacciones:    {len(df):>12,}")
    print(f"Clientes únicos:  {df['CustomerID'].nunique():>12,}")
    print(f"Productos únicos: {df['ProductID'].nunique():>12,}")
    print(f"Revenue total:    ${df['Revenue'].sum():>12,.2f}")
    print(f"Ticket promedio:  ${df['Revenue'].mean():>12,.2f}")
    print(f"GrossProfit tot:  ${df['GrossProfit'].sum():>12,.2f}")
    print(f"Margen promedio:  {(df['GrossProfit'].sum() / df['Revenue'].sum() * 100):>11.2f}%")
    print()
    print("Revenue por Región:")
    print(df.groupby("Region", observed=True)["Revenue"].sum().round(2).sort_values(ascending=False))
    print()
    print("Revenue por Categoría:")
    print(df.groupby("Category", observed=True)["Revenue"].sum().round(2).sort_values(ascending=False))
    print()
    print("Distribución RFM:")
    print(
        df.drop_duplicates("CustomerID")
        .groupby("RFM_Segment", observed=True)
        .size()
        .sort_values(ascending=False)
    )
    print()
    print(f"Output: {config.MASTER_OUTPUT}")


def run() -> pd.DataFrame:
    """Pipeline completo. Retorna el df master y lo escribe en Parquet."""
    print("[1/6] Cargando fuentes Kaggle...")
    customers, products, transactions = load_kaggle_sources()

    print("[2/6] Validando integridad de fuentes...")
    validate_sources(customers, products, transactions)

    print("[3/6] Merge limpio (sin Price_x/Price_y)...")
    df = merge_clean(customers, products, transactions)

    print("[4/6] Dimensiones temporales + rentabilidad (márgenes por categoría)...")
    df = add_time_dimensions(df)
    df = add_profitability(df)

    print("[5/6] Segmentación RFM a nivel cliente...")
    df = attach_rfm(df)
    df = attach_fx(df)

    print("[6/6] Validando contrato de salida...")
    validate_output(df)

    config.MASTER_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(config.MASTER_OUTPUT, index=False, compression="snappy")

    print_summary(df)
    return df


def main() -> None:
    try:
        run()
    except AssertionError as exc:
        print(f"ERROR de validación: {exc}", file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError as exc:
        print(f"ERROR archivo faltante: {exc}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
