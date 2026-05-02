"""Pure functions: each takes a DataFrame and returns a new DataFrame."""

from __future__ import annotations

import functools
import warnings

import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder, MinMaxScaler, StandardScaler

from src.logger import get_logger

log = get_logger(__name__)


def _logged(fn):
    """Decorator: log entry params and resulting shape change for any cleaner."""

    @functools.wraps(fn)
    def wrapper(df: pd.DataFrame, **kwargs):
        log.debug("%s called: shape_in=%s params=%s", fn.__name__, df.shape, kwargs)
        result = fn(df, **kwargs)
        log.info(
            "op=%s | shape %s -> %s | nulls %d -> %d",
            fn.__name__,
            df.shape,
            result.shape,
            int(df.isna().sum().sum()),
            int(result.isna().sum().sum()),
        )
        return result

    return wrapper


@_logged
def drop_columns(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    return df.drop(columns=[c for c in columns if c in df.columns])


@_logged
def rename_column(df: pd.DataFrame, old: str, new: str) -> pd.DataFrame:
    return df.rename(columns={old: new})


@_logged
def fill_nulls(
    df: pd.DataFrame,
    column: str,
    strategy: str,
    constant=None,
) -> pd.DataFrame:
    """strategy: drop_row | drop_column | mean | median | mode | constant | ffill"""
    df = df.copy()
    s = df[column]

    if strategy == "drop_row":
        return df.dropna(subset=[column])
    if strategy == "drop_column":
        return df.drop(columns=[column])
    if strategy == "mean":
        df[column] = s.fillna(s.mean())
    elif strategy == "median":
        df[column] = s.fillna(s.median())
    elif strategy == "mode":
        mode = s.mode(dropna=True)
        if not mode.empty:
            df[column] = s.fillna(mode.iloc[0])
    elif strategy == "constant":
        df[column] = s.fillna(constant)
    elif strategy == "ffill":
        df[column] = s.ffill()
    else:
        raise ValueError(f"Unknown strategy: {strategy}")
    return df


@_logged
def drop_duplicates(df: pd.DataFrame, subset: list[str] | None = None) -> pd.DataFrame:
    return df.drop_duplicates(subset=subset or None).reset_index(drop=True)


@_logged
def convert_dtype(
    df: pd.DataFrame,
    column: str,
    target: str,
    date_format: str | None = None,
) -> pd.DataFrame:
    """target: numeric | datetime | category | bool | string"""
    df = df.copy()
    s = df[column]
    if target == "numeric":
        df[column] = pd.to_numeric(s, errors="coerce")
    elif target == "datetime":
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            df[column] = pd.to_datetime(s, format=date_format, errors="coerce")
    elif target == "category":
        df[column] = s.astype("category")
    elif target == "bool":
        df[column] = s.astype("bool")
    elif target == "string":
        df[column] = s.astype("string")
    else:
        raise ValueError(f"Unknown target: {target}")
    return df


@_logged
def handle_outliers(df: pd.DataFrame, column: str, method: str) -> pd.DataFrame:
    """method: iqr_clip | iqr_remove (numeric columns only)."""
    df = df.copy()
    s = df[column]
    if not np.issubdtype(s.dtype, np.number):
        return df
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    n_out = int(((s < lower) | (s > upper)).sum())
    log.debug("handle_outliers: column=%s bounds=[%.4f, %.4f] outliers=%d", column, lower, upper, n_out)
    if method == "iqr_clip":
        df[column] = s.clip(lower=lower, upper=upper)
    elif method == "iqr_remove":
        df = df[(s >= lower) & (s <= upper)].reset_index(drop=True)
    else:
        raise ValueError(f"Unknown method: {method}")
    return df


@_logged
def encode_categorical(df: pd.DataFrame, column: str, method: str) -> pd.DataFrame:
    """method: label | onehot"""
    df = df.copy()
    if method == "label":
        s = df[column].astype("string").fillna("__missing__")
        df[column] = LabelEncoder().fit_transform(s)
    elif method == "onehot":
        dummies = pd.get_dummies(df[column], prefix=column, dummy_na=False).astype(int)
        df = pd.concat([df.drop(columns=[column]), dummies], axis=1)
    else:
        raise ValueError(f"Unknown method: {method}")
    return df


@_logged
def scale_numeric(df: pd.DataFrame, column: str, method: str) -> pd.DataFrame:
    """method: standard | minmax"""
    df = df.copy()
    values = df[[column]].astype(float)
    scaler = StandardScaler() if method == "standard" else MinMaxScaler()
    df[column] = scaler.fit_transform(values)
    return df


OPS = {
    "drop_columns": drop_columns,
    "rename_column": rename_column,
    "fill_nulls": fill_nulls,
    "drop_duplicates": drop_duplicates,
    "convert_dtype": convert_dtype,
    "handle_outliers": handle_outliers,
    "encode_categorical": encode_categorical,
    "scale_numeric": scale_numeric,
}
