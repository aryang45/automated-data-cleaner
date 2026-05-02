"""Shared session-state helpers for all pages."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.logger import get_logger
from src.pipeline import Pipeline

log = get_logger(__name__)


def init() -> None:
    if "df_original" not in st.session_state:
        st.session_state.df_original = None
    if "pipeline" not in st.session_state:
        st.session_state.pipeline = Pipeline()
    if "filename" not in st.session_state:
        st.session_state.filename = None


def has_data() -> bool:
    return st.session_state.get("df_original") is not None


def set_data(df: pd.DataFrame, filename: str) -> None:
    log.info("session: new dataset loaded | file=%s shape=%s", filename, df.shape)
    st.session_state.df_original = df
    st.session_state.filename = filename
    st.session_state.pipeline = Pipeline()


def current_df() -> pd.DataFrame:
    return st.session_state.pipeline.apply(st.session_state.df_original)


def require_data() -> bool:
    """Show a friendly message if no file has been uploaded; return False if so."""
    init()
    if not has_data():
        st.info("Upload a dataset on the **Home** page to get started.")
        return False
    return True
