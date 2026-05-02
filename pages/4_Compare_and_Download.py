"""Compare before/after and download the cleaned dataset."""

import io

import numpy as np
import pandas as pd
import streamlit as st

from src import state, ui, visualizations as viz
from src.profiler import summary

ui.setup("Compare & Download")

if not state.require_data():
    st.stop()

ui.page_header(
    "Compare & Download",
    "Side-by-side before/after metrics, distribution overlay, and the export.",
)
ui.step_indicator(active=5)

before = st.session_state.df_original
after = state.current_df()

st.markdown("##### Side by side")
sb, sa = summary(before), summary(after)

cols = st.columns(2)
with cols[0]:
    with st.container(border=True):
        st.markdown("**Before**")
        a, b = st.columns(2)
        a.metric("Rows", f"{sb['rows']:,}")
        b.metric("Columns", sb["columns"])
        a.metric("Nulls", f"{sb['nulls']:,}")
        b.metric("Duplicates", sb["duplicates"])

with cols[1]:
    with st.container(border=True):
        st.markdown("**After**")
        a, b = st.columns(2)
        a.metric("Rows", f"{sa['rows']:,}", delta=sa["rows"] - sb["rows"])
        b.metric("Columns", sa["columns"], delta=sa["columns"] - sb["columns"])
        a.metric(
            "Nulls", f"{sa['nulls']:,}",
            delta=sa["nulls"] - sb["nulls"], delta_color="inverse",
        )
        b.metric(
            "Duplicates", sa["duplicates"],
            delta=sa["duplicates"] - sb["duplicates"], delta_color="inverse",
        )

st.markdown("##### Distribution overlay")
shared_numeric = [
    c for c in after.columns
    if c in before.columns
    and np.issubdtype(after[c].dtype, np.number)
    and np.issubdtype(before[c].dtype, np.number)
]
if shared_numeric:
    with st.container(border=True):
        col = st.selectbox("Numeric column", shared_numeric)
    st.plotly_chart(
        viz.overlay_distribution(before[col].dropna(), after[col].dropna(), col),
        use_container_width=True,
    )
else:
    st.caption("No shared numeric column to overlay.")

st.markdown("##### Cleaned preview")
with st.container(border=True):
    st.dataframe(after.head(20), use_container_width=True)

st.markdown("##### Download")
csv_bytes = after.to_csv(index=False).encode("utf-8")

xlsx_buf = io.BytesIO()
with pd.ExcelWriter(xlsx_buf, engine="openpyxl") as writer:
    after.to_excel(writer, index=False, sheet_name="cleaned")
xlsx_bytes = xlsx_buf.getvalue()

base = (st.session_state.filename or "data").rsplit(".", 1)[0]

with st.container(border=True):
    c1, c2 = st.columns(2)
    c1.download_button(
        "Download CSV",
        data=csv_bytes,
        file_name=f"{base}_cleaned.csv",
        mime="text/csv",
        type="primary",
        use_container_width=True,
    )
    c2.download_button(
        "Download Excel",
        data=xlsx_bytes,
        file_name=f"{base}_cleaned.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )
