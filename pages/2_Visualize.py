"""Visualize page: interactive Plotly charts and a Seaborn heatmap."""

import numpy as np
import streamlit as st

from src import state, ui, visualizations as viz

ui.setup("Visualize")

if not state.require_data():
    st.stop()

ui.page_header(
    "Visualize",
    "Build intuition for the data. Spot outliers, skew, correlations, and rare categories before you clean.",
)
ui.step_indicator(active=3)

df = state.current_df()
numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
object_cols = [c for c in df.columns if c not in numeric_cols]

tab_hist, tab_box, tab_scatter, tab_bar, tab_corr = st.tabs(
    ["Histogram", "Box plot", "Scatter", "Top values", "Correlation"]
)

with tab_hist:
    if not numeric_cols:
        st.info("No numeric columns available.")
    else:
        with st.container(border=True):
            col = st.selectbox("Numeric column", numeric_cols, key="hist_col")
            bins = st.slider("Bins", 5, 100, 30)
        st.plotly_chart(viz.histogram(df, col, bins), use_container_width=True)

with tab_box:
    if not numeric_cols:
        st.info("No numeric columns available.")
    else:
        with st.container(border=True):
            col = st.selectbox("Numeric column", numeric_cols, key="box_col")
        st.plotly_chart(viz.box(df, col), use_container_width=True)
        st.caption("Dots beyond the whiskers are outliers (1.5 x IQR rule).")

with tab_scatter:
    if len(numeric_cols) < 2:
        st.info("Need at least two numeric columns.")
    else:
        with st.container(border=True):
            c1, c2, c3 = st.columns(3)
            x = c1.selectbox("X axis", numeric_cols, key="scatter_x")
            y = c2.selectbox(
                "Y axis", numeric_cols,
                index=min(1, len(numeric_cols) - 1), key="scatter_y",
            )
            color = c3.selectbox(
                "Color (optional)", ["(none)"] + df.columns.tolist(), key="scatter_color"
            )
            color_arg = None if color == "(none)" else color
        st.plotly_chart(viz.scatter(df, x, y, color_arg), use_container_width=True)

with tab_bar:
    if not object_cols:
        st.info("No categorical columns available.")
    else:
        with st.container(border=True):
            col = st.selectbox("Categorical column", object_cols, key="bar_col")
            n = st.slider("Top N", 3, 30, 10)
        st.plotly_chart(viz.top_n_bar(df, col, n), use_container_width=True)

with tab_corr:
    fig = viz.correlation_heatmap(df)
    if fig is None:
        st.info("Need at least two numeric columns for a correlation heatmap.")
    else:
        st.pyplot(fig, use_container_width=True)
