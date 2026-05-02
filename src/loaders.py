"""Read uploaded files of various formats into a pandas DataFrame."""

from __future__ import annotations

import csv
import io

import chardet
import pandas as pd

from src.logger import get_logger

log = get_logger(__name__)


def _detect_encoding(raw: bytes) -> str:
    guess = chardet.detect(raw[:50_000])
    encoding = guess.get("encoding") or "utf-8"
    log.debug("detected encoding=%s confidence=%.2f", encoding, guess.get("confidence") or 0)
    return encoding


def _detect_delimiter(text: str) -> str:
    sample = text[:8000]
    try:
        delim = csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
        log.debug("detected delimiter=%r", delim)
        return delim
    except csv.Error:
        log.debug("delimiter detection failed; falling back to ','")
        return ","


def read_any(uploaded_file) -> pd.DataFrame:
    """Read a Streamlit-uploaded file based on its extension."""
    name = uploaded_file.name.lower()
    raw = uploaded_file.getvalue()
    log.info("read_any: file=%s size=%.1fKB", uploaded_file.name, len(raw) / 1024)

    if name.endswith((".csv", ".tsv", ".txt")):
        encoding = _detect_encoding(raw)
        text = raw.decode(encoding, errors="replace")
        sep = "\t" if name.endswith(".tsv") else _detect_delimiter(text)
        df = pd.read_csv(io.StringIO(text), sep=sep)
    elif name.endswith((".xlsx", ".xls")):
        df = pd.read_excel(io.BytesIO(raw))
    elif name.endswith(".json"):
        df = pd.read_json(io.BytesIO(raw))
    else:
        log.error("unsupported file type: %s", uploaded_file.name)
        raise ValueError(f"Unsupported file type: {uploaded_file.name}")

    log.info(
        "read_any: loaded %d rows x %d cols | dtypes=%s",
        df.shape[0], df.shape[1], dict(df.dtypes.astype(str).value_counts()),
    )
    return df
