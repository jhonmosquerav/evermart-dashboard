"""Carga de datasets para las páginas de la app · con cache ligero."""

from __future__ import annotations

from functools import lru_cache

import pandas as pd

from evermart_dashboard import config


@lru_cache(maxsize=1)
def load_master() -> pd.DataFrame:
    return pd.read_parquet(config.resolve_data_path(config.MASTER_OUTPUT))


@lru_cache(maxsize=1)
def load_reviews() -> pd.DataFrame:
    try:
        path = config.resolve_data_path(config.REVIEWS_PROCESSED)
    except FileNotFoundError:
        return pd.DataFrame()
    return pd.read_parquet(path)


@lru_cache(maxsize=1)
def load_fx() -> pd.DataFrame:
    try:
        path = config.resolve_data_path(config.FX_PROCESSED)
    except FileNotFoundError:
        return pd.DataFrame()
    return pd.read_parquet(path)
