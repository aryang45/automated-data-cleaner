"""Chart helpers used by the Visualize page."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import seaborn as sns


def histogram(df: pd.DataFrame, column: str, bins: int = 30):
    return px.histogram(df, x=column, nbins=bins, title=f"Distribution of {column}")


def box(df: pd.DataFrame, column: str):
    return px.box(df, y=column, points="outliers", title=f"Box plot: {column}")


def scatter(df: pd.DataFrame, x: str, y: str, color: str | None = None):
    return px.scatter(df, x=x, y=y, color=color, title=f"{y} vs {x}")


def top_n_bar(df: pd.DataFrame, column: str, n: int = 10):
    counts = df[column].value_counts(dropna=False).head(n).reset_index()
    counts.columns = [column, "count"]
    return px.bar(counts, x=column, y="count", title=f"Top {n} values of {column}")


def correlation_heatmap(df: pd.DataFrame):
    numeric = df.select_dtypes(include=np.number)
    if numeric.shape[1] < 2:
        return None
    fig, ax = plt.subplots(figsize=(min(1 + 0.6 * numeric.shape[1], 12), min(1 + 0.5 * numeric.shape[1], 10)))
    sns.heatmap(numeric.corr(), annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax)
    ax.set_title("Correlation heatmap (numeric columns)")
    return fig


def overlay_distribution(before: pd.Series, after: pd.Series, column: str):
    df = pd.DataFrame({
        "value": pd.concat([before, after], ignore_index=True),
        "stage": ["before"] * len(before) + ["after"] * len(after),
    })
    return px.histogram(
        df, x="value", color="stage", barmode="overlay", nbins=40, opacity=0.6,
        title=f"{column}: before vs after",
    )
