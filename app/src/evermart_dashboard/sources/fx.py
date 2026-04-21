"""Fuente 2 · FX histórico 2024 desde Frankfurter API (ECB · open data).

Cumple requisito de rúbrica "API pública". Base USD, símbolos COP, BRL, MXN, EUR.
Snapshot local una vez para reproducibilidad del entregable.
"""

from __future__ import annotations

import json

import pandas as pd
import requests

from evermart_dashboard import config

ENDPOINT = "https://api.frankfurter.dev/v1/2024-01-01..2024-12-31"
PARAMS = {"base": "USD", "symbols": "COP,BRL,MXN,EUR"}


def fetch() -> dict:
    """Descargar rango histórico 2024 desde Frankfurter."""
    print(f"[fx] GET {ENDPOINT}")
    r = requests.get(ENDPOINT, params=PARAMS, timeout=30)
    r.raise_for_status()
    data = r.json()
    return data


def to_dataframe(payload: dict) -> pd.DataFrame:
    """Convertir payload Frankfurter a DataFrame wide (fecha × monedas)."""
    rates = payload["rates"]  # dict {date: {currency: rate}}
    rows: list[dict] = []
    for date_str, currencies in rates.items():
        row = {"date": date_str, "base": payload.get("base", "USD")}
        row.update(currencies)
        rows.append(row)
    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    df["date"] = pd.to_datetime(df["date"])
    return df


def run() -> pd.DataFrame:
    """Descargar, persistir raw JSON y Parquet procesado."""
    config.DATA_RAW.mkdir(parents=True, exist_ok=True)
    config.DATA_PROCESSED.mkdir(parents=True, exist_ok=True)

    payload = fetch()

    with config.FX_RAW.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    df = to_dataframe(payload)
    df.to_parquet(config.FX_PROCESSED, index=False, compression="snappy")

    print(f"[fx] {len(df)} días obtenidos · rango {df['date'].min().date()} → {df['date'].max().date()}")
    print(f"[fx] Monedas: {[c for c in df.columns if c not in ('date', 'base')]}")
    print(f"[fx] COP/USD: min {df['COP'].min():.2f} · max {df['COP'].max():.2f} · prom {df['COP'].mean():.2f}")
    print(f"[fx] Raw:     {config.FX_RAW}")
    print(f"[fx] Parquet: {config.FX_PROCESSED}")
    return df


def main() -> None:
    run()


if __name__ == "__main__":
    main()
