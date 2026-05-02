"""Compute summary statistics for a DataFrame and each of its columns."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.logger import get_logger

log = get_logger(__name__)


def iqr_outlier_count(s: pd.Series) -> int:
    """Count values outside [Q1 - 1.5*IQR, Q3 + 1.5*IQR]."""
    s = s.dropna()
    if len(s) < 4 or not np.issubdtype(s.dtype, np.number):
        return 0
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return int(((s < lower) | (s > upper)).sum())


def column_profile(df: pd.DataFrame) -> pd.DataFrame:
    """Return a per-column health table."""
    log.debug("column_profile: profiling %d cols on shape %s", df.shape[1], df.shape)
    rows = []
    for col in df.columns:
        s = df[col]
        n = len(s)
        nulls = int(s.isna().sum())
        uniques = int(s.nunique(dropna=True))
        info = {
            "column": col,
            "dtype": str(s.dtype),
            "nulls": nulls,
            "null_%": round(100 * nulls / n, 2) if n else 0.0,
            "unique": uniques,
            "min": None, "max": None, "mean": None, "median": None, "std": None,
            "outliers (IQR)": 0,
            "top": None,
        }
        if np.issubdtype(s.dtype, np.number):
            info["min"] = round(float(s.min(skipna=True)), 4) if nulls < n else None
            info["max"] = round(float(s.max(skipna=True)), 4) if nulls < n else None
            info["mean"] = round(float(s.mean(skipna=True)), 4) if nulls < n else None
            info["median"] = round(float(s.median(skipna=True)), 4) if nulls < n else None
            info["std"] = round(float(s.std(skipna=True)), 4) if nulls < n else None
            info["outliers (IQR)"] = iqr_outlier_count(s)
        else:
            mode = s.mode(dropna=True)
            info["top"] = str(mode.iloc[0]) if not mode.empty else None
        rows.append(info)
    return pd.DataFrame(rows)


def summary(df: pd.DataFrame) -> dict:
    """Headline numbers shown on the Profile page."""
    rows, cols = df.shape
    nulls = int(df.isna().sum().sum())
    total_cells = rows * cols if cols else 0
    s = {
        "rows": rows,
        "columns": cols,
        "nulls": nulls,
        "null_pct": round(100 * nulls / total_cells, 2) if total_cells else 0.0,
        "duplicates": int(df.duplicated().sum()),
        "memory_kb": round(float(df.memory_usage(deep=True).sum()) / 1024, 1),
    }
    log.debug(
        "summary: rows=%d cols=%d nulls=%d (%.2f%%) dupes=%d mem=%sKB",
        s["rows"], s["columns"], s["nulls"], s["null_pct"], s["duplicates"], s["memory_kb"],
    )
    return s
