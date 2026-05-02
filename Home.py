"""Automated Data Cleaner - landing page."""

from pathlib import Path

import streamlit as st

from src import state, ui
from src.loaders import read_any
from src.logger import get_logger

log = get_logger(__name__)

ui.setup("Home")
state.init()

ui.hero(
    "Automated Data Cleaner",
    "Take a messy dataset from raw to ready in minutes. See what's wrong, "
    "fix it column by column, and export the result. You stay in control of "
    "every decision.",
)

if not state.has_data():
    ui.feature_cards([
        ("STEP 01", "Profile", "Headline metrics and a per-column health table that flags nulls, duplicates, outliers, constant columns, and identifier-like fields."),
        ("STEP 02", "Visualize", "Interactive Plotly charts plus a correlation heatmap to spot skew, outliers, and redundant columns."),
        ("STEP 03", "Clean", "Pick a column, pick a strategy, apply. Or click Auto Clean and review the proposed steps before committing."),
        ("STEP 04", "Export", "Side-by-side before/after comparison and one-click export to CSV or Excel."),
    ])

ui.step_indicator(active=2 if state.has_data() else 1)

st.subheader("Upload your dataset")
uploaded = st.file_uploader(
    "Drop a file here  -  CSV, TSV, Excel (.xlsx / .xls), or JSON",
    type=["csv", "tsv", "txt", "xlsx", "xls", "json"],
    label_visibility="visible",
)

if uploaded is not None:
    try:
        log.info("upload event: filename=%s", uploaded.name)
        df = read_any(uploaded)
        state.set_data(df, uploaded.name)
        st.success(
            f"Loaded `{uploaded.name}` - {df.shape[0]:,} rows x {df.shape[1]} columns."
        )
    except Exception as e:
        log.exception("upload failed: %s", e)
        st.error(f"Could not read file: {e}")

if state.has_data():
    df = st.session_state.df_original
    with st.container(border=True):
        st.markdown("**Preview**  -  first 20 rows")
        st.dataframe(df.head(20), use_container_width=True, height=380)
        st.caption(
            f"Showing 20 of {len(df):,} rows. "
            "Open **Profile** in the sidebar next."
        )
else:
    sample_path = Path("sample_data") / "titanic_messy.csv"
    with st.container(border=True):
        st.markdown("#### Don't have a dataset on hand?")
        st.markdown(
            "Use the bundled sample CSV to try the full flow. It contains 503 "
            "rows with intentionally messy values: nulls in `age` and `cabin`, "
            "duplicate rows, heavy outliers in `fare`, numbers stored as strings, "
            "dates stored as strings, a constant column, and an identifier column."
        )
        if sample_path.exists():
            with sample_path.open("rb") as f:
                st.download_button(
                    "Download sample CSV",
                    data=f.read(),
                    file_name="titanic_messy.csv",
                    mime="text/csv",
                    type="primary",
                )
        else:
            st.caption("Run `python sample_data/generate.py` to create the sample file.")
