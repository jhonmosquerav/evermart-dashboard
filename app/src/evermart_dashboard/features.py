"""Feature engineering · RFM correcto a nivel cliente y utilidades."""

from __future__ import annotations

import pandas as pd


def compute_rfm(df: pd.DataFrame, snapshot_date: pd.Timestamp | None = None) -> pd.DataFrame:
    """Calcular scores RFM y segmento por CustomerID.

    Corrige el error del notebook original que segmentaba por transacción.
    Aquí cada cliente recibe UN score y UN segmento.

    Args:
        df: DataFrame integrado con columnas CustomerID, TransactionDate, Revenue.
        snapshot_date: Fecha de referencia para Recency. Default: máx TransactionDate + 1 día.

    Returns:
        DataFrame con columnas CustomerID, RFM_R, RFM_F, RFM_M, RFM_Segment.
    """
    if snapshot_date is None:
        snapshot_date = df["TransactionDate"].max() + pd.Timedelta(days=1)

    agg = df.groupby("CustomerID").agg(
        Recency=("TransactionDate", lambda s: (snapshot_date - s.max()).days),
        Frequency=("TransactionDate", "count"),
        Monetary=("Revenue", "sum"),
    )

    # Scoring 1-5 · quintiles. Recency invertido (menos días = mejor).
    agg["RFM_R"] = pd.qcut(agg["Recency"], q=5, labels=[5, 4, 3, 2, 1]).astype(int)
    agg["RFM_F"] = pd.qcut(agg["Frequency"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    agg["RFM_M"] = pd.qcut(agg["Monetary"], q=5, labels=[1, 2, 3, 4, 5]).astype(int)

    # Segmentación simplificada 5 clases
    agg["RFM_Segment"] = agg.apply(_classify_segment, axis=1)

    return agg.reset_index()[["CustomerID", "RFM_R", "RFM_F", "RFM_M", "RFM_Segment"]]


def _classify_segment(row: pd.Series) -> str:
    """Clasificar cliente en 5 segmentos accionables a partir de R, F, M (1-5 cada uno)."""
    r, f, m = row["RFM_R"], row["RFM_F"], row["RFM_M"]
    rfm_sum = r + f + m

    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    if r >= 3 and f >= 3 and m >= 3:
        return "Loyal"
    if r >= 3 and rfm_sum >= 8:
        return "Potential"
    if r <= 2 and f >= 3:
        return "At-Risk"
    return "Lost"


def compute_cagr(series: pd.Series, periods_per_year: float = 12.0) -> float:
    """Crecimiento anualizado compuesto correcto (reemplaza el 'promedio de pct_change' del notebook original).

    Args:
        series: Serie temporal de valores positivos (ej: revenue mensual).
        periods_per_year: Periodos por año (12 para mensual, 4 para trimestral).

    Returns:
        CAGR como decimal (0.15 = 15%).
    """
    clean = series.dropna()
    if len(clean) < 2:
        return 0.0
    first, last = clean.iloc[0], clean.iloc[-1]
    if first <= 0:
        return 0.0
    n_periods = len(clean) - 1
    years = n_periods / periods_per_year
    return (last / first) ** (1 / years) - 1
