"""Heuristic-based suggestions for the optional one-click 'Auto Clean'."""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

from src.logger import get_logger

log = get_logger(__name__)


def suggest(df: pd.DataFrame) -> list[dict]:
    """Return a list of suggested {op, params, description} dicts.

    The user reviews and selectively applies them.
    """
    log.info("auto_clean.suggest: scanning %d rows x %d cols", df.shape[0], df.shape[1])

    suggestions: list[dict] = []
    n_rows = len(df)

    high_null = [c for c in df.columns if df[c].isna().mean() > 0.7]
    if high_null:
        suggestions.append({
            "op": "drop_columns",
            "params": {"columns": high_null},
            "description": f"Drop columns with >70% nulls: {', '.join(high_null)}",
        })

    constant = [c for c in df.columns if c not in high_null and df[c].nunique(dropna=True) <= 1]
    if constant:
        suggestions.append({
            "op": "drop_columns",
            "params": {"columns": constant},
            "description": f"Drop constant columns: {', '.join(constant)}",
        })

    likely_id = [
        c for c in df.columns
        if c not in high_null and c not in constant
        and df[c].dtype == "object"
        and df[c].nunique(dropna=True) == n_rows
    ]
    if likely_id:
        suggestions.append({
            "op": "drop_columns",
            "params": {"columns": likely_id},
            "description": f"Drop likely-identifier columns: {', '.join(likely_id)}",
        })

    skip = set(high_null) | set(constant) | set(likely_id)

    if df.duplicated().any():
        suggestions.append({
            "op": "drop_duplicates",
            "params": {"subset": None},
            "description": f"Drop {int(df.duplicated().sum())} exact duplicate rows",
        })

    for col in df.columns:
        if col in skip or df[col].dtype != "object":
            continue
        sample = df[col].dropna().astype(str).head(50)
        if sample.empty:
            continue
        coerced = pd.to_numeric(sample, errors="coerce")
        if coerced.notna().mean() > 0.9:
            suggestions.append({
                "op": "convert_dtype",
                "params": {"column": col, "target": "numeric"},
                "description": f"Convert '{col}' to numeric (looks numeric)",
            })

    for col in df.columns:
        if col in skip or df[col].dtype != "object":
            continue
        sample = df[col].dropna().astype(str).head(50)
        if sample.empty:
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            parsed = pd.to_datetime(sample, errors="coerce")
        if parsed.notna().mean() > 0.9:
            suggestions.append({
                "op": "convert_dtype",
                "params": {"column": col, "target": "datetime"},
                "description": f"Parse '{col}' as datetime (looks like dates)",
            })

    for col in df.columns:
        if col in skip or df[col].isna().sum() == 0:
            continue
        if np.issubdtype(df[col].dtype, np.number):
            median = df[col].median()
            suggestions.append({
                "op": "fill_nulls",
                "params": {"column": col, "strategy": "median"},
                "description": f"Fill nulls in '{col}' with median ({round(float(median), 3)})",
            })
        else:
            mode = df[col].mode(dropna=True)
            if not mode.empty:
                suggestions.append({
                    "op": "fill_nulls",
                    "params": {"column": col, "strategy": "mode"},
                    "description": f"Fill nulls in '{col}' with mode ('{mode.iloc[0]}')",
                })

    for col in df.columns:
        if col in skip or not np.issubdtype(df[col].dtype, np.number):
            continue
        s = df[col].dropna()
        if len(s) < 4:
            continue
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        if iqr == 0:
            continue
        n_out = int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())
        if n_out > 0:
            suggestions.append({
                "op": "handle_outliers",
                "params": {"column": col, "method": "iqr_clip"},
                "description": f"IQR-clip {n_out} outliers in '{col}'",
            })

    log.info("auto_clean.suggest: generated %d suggestions", len(suggestions))
    for s in suggestions:
        log.debug("  -> %s | %s | %s", s["op"], s["params"], s["description"])
    return suggestions
