"""Profile page: stats and per-column health."""

import streamlit as st

from src import state, ui
from src.profiler import column_profile, summary

ui.setup("Profile")

if not state.require_data():
    st.stop()

ui.page_header(
    "Profile",
    "Headline numbers and a per-column health table. Cells highlighted in red are >20% null.",
)
ui.step_indicator(active=2)

df = state.current_df()
s = summary(df)

st.markdown("##### Headline numbers")
c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Rows", f"{s['rows']:,}")
c2.metric("Columns", s["columns"])
c3.metric("Nulls", f"{s['nulls']:,}")
c4.metric("Cells null %", f"{s['null_pct']}%")
c5.metric("Duplicates", s["duplicates"])
c6.metric("Memory (KB)", s["memory_kb"])

st.markdown("##### Per-column health")
prof = column_profile(df)


def _highlight_nulls(val):
    try:
        v = float(val)
    except (TypeError, ValueError):
        return ""
    if v > 20:
        return "background-color: #fee2e2; color: #991b1b;"
    if v > 5:
        return "background-color: #fef3c7; color: #92400e;"
    return ""


with st.container(border=True):
    styled = prof.style.applymap(_highlight_nulls, subset=["null_%"])
    st.dataframe(styled, use_container_width=True, height=min(60 + 35 * len(prof), 600))

flags = []
for _, row in prof.iterrows():
    if row["unique"] == 1:
        flags.append(f"`{row['column']}` is a constant column (only one unique value).")
    if row["unique"] == s["rows"] and row["dtype"] == "object":
        flags.append(f"`{row['column']}` looks like an identifier (every value unique).")
    if row["null_%"] > 70:
        flags.append(f"`{row['column']}` is {row['null_%']}% null - consider dropping.")

if flags:
    st.markdown("##### Flags")
    with st.container(border=True):
        for f in flags:
            st.markdown("- " + f)
