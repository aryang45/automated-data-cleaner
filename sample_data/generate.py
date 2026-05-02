"""Generate a synthetic messy dataset for demoing the app.

Run from the project root:

    python sample_data/generate.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


def make_messy(n: int = 500, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    df = pd.DataFrame({
        "passenger_id": np.arange(1, n + 1),
        "name": [f"Person_{i}" for i in range(n)],
        "age": rng.normal(loc=30, scale=12, size=n).round(1),
        "fare": rng.exponential(scale=30, size=n).round(2),
        "sex": rng.choice(["male", "female"], size=n, p=[0.6, 0.4]),
        "embarked": rng.choice(["S", "C", "Q"], size=n, p=[0.7, 0.2, 0.1]),
        "cabin": rng.choice(["A", "B", "C", "D", "E", None], size=n, p=[0.05, 0.05, 0.05, 0.04, 0.04, 0.77]),
        "survived": rng.choice([0, 1], size=n, p=[0.6, 0.4]),
        "ticket_price_str": [f"{x:.2f}" for x in rng.normal(loc=100, scale=20, size=n)],
        "join_date": pd.date_range("2024-01-01", periods=n, freq="D").strftime("%d/%m/%Y"),
        "constant_col": ["x"] * n,
    })

    null_idx = rng.choice(n, size=int(n * 0.2), replace=False)
    df.loc[null_idx, "age"] = np.nan

    null_idx = rng.choice(n, size=int(n * 0.05), replace=False)
    df.loc[null_idx, "embarked"] = None

    outlier_idx = rng.choice(n, size=10, replace=False)
    df.loc[outlier_idx, "fare"] = df.loc[outlier_idx, "fare"] * 30

    bad_idx = rng.choice(n, size=5, replace=False)
    df.loc[bad_idx, "ticket_price_str"] = "unknown"

    dupes = df.sample(n=3, random_state=seed).copy()
    df = pd.concat([df, dupes], ignore_index=True)

    return df.sample(frac=1, random_state=seed).reset_index(drop=True)


def main() -> None:
    out = Path(__file__).parent / "titanic_messy.csv"
    df = make_messy()
    df.to_csv(out, index=False)
    print(f"Wrote {out} ({len(df)} rows, {df.shape[1]} columns)")


if __name__ == "__main__":
    main()
