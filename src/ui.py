"""Shared UI helpers: dark-theme CSS, hero, step indicator, page header."""

from __future__ import annotations

import streamlit as st

BRAND = "Automated Data Cleaner"
TAGLINE = "Profile, visualize, clean, export."

CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    html, body, [class*="css"], .stApp, .stMarkdown, .stButton, .stSelectbox, .stTextInput, .stTabs {
        font-family: 'Inter', system-ui, -apple-system, sans-serif !important;
    }
    code, pre, kbd { font-family: 'JetBrains Mono', monospace !important; font-size: 0.88em; }

    /* ---------- Layout ---------- */
    .stApp { background: #0a0e1a; }
    .block-container { padding-top: 1.4rem !important; max-width: 1280px; }

    /* ---------- Sidebar branding ---------- */
    [data-testid="stSidebar"] { background: #07091308; border-right: 1px solid #1e2433; }
    [data-testid="stSidebarNav"] { padding-top: 1rem; }
    [data-testid="stSidebarNav"]::before {
        content: "Automated Data Cleaner";
        display: block;
        padding: 0.5rem 1rem 0.1rem 1rem;
        font-size: 1.05rem;
        font-weight: 700;
        letter-spacing: -0.01em;
        background: linear-gradient(135deg, #06b6d4, #818cf8 50%, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    [data-testid="stSidebarNav"]::after {
        content: "Profile, visualize, clean, export.";
        display: block;
        padding: 0 1rem 1rem 1rem;
        font-size: 0.72rem;
        color: #64748b;
        margin-top: 0;
    }
    [data-testid="stSidebarNav"] a { border-radius: 8px; }

    /* ---------- Hero ---------- */
    .hero {
        background:
            radial-gradient(ellipse at top right, rgba(192, 132, 252, 0.18), transparent 55%),
            radial-gradient(ellipse at bottom left, rgba(6, 182, 212, 0.14), transparent 55%),
            linear-gradient(135deg, #131826 0%, #1a2030 100%);
        border: 1px solid #2d3548;
        color: #f1f5f9;
        padding: 2.6rem 2.4rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        position: relative;
        overflow: hidden;
    }
    .hero h1 {
        margin: 0;
        font-size: 2.6rem;
        font-weight: 700;
        letter-spacing: -0.025em;
        line-height: 1.1;
        background: linear-gradient(135deg, #06b6d4, #818cf8 50%, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    .hero .lead {
        color: #cbd5e1;
        margin: 0.85rem 0 0 0;
        font-size: 1.08rem;
        line-height: 1.55;
        max-width: 720px;
    }

    /* ---------- Page header (sub-pages) ---------- */
    .page-head {
        padding: 1.4rem 1.6rem;
        background: linear-gradient(135deg, #131826, #1a2030);
        border: 1px solid #2d3548;
        border-radius: 14px;
        margin-bottom: 1.25rem;
        position: relative;
        overflow: hidden;
    }
    .page-head::before {
        content: "";
        position: absolute;
        left: 0; top: 1.2rem; bottom: 1.2rem;
        width: 3px;
        background: linear-gradient(180deg, #06b6d4, #818cf8, #c084fc);
        border-radius: 0 4px 4px 0;
    }
    .page-head h2 {
        margin: 0; padding-left: 0.6rem;
        color: #f1f5f9;
        font-size: 1.55rem;
        font-weight: 700;
        letter-spacing: -0.01em;
    }
    .page-head p {
        margin: 0.3rem 0 0 0; padding-left: 0.6rem;
        color: #94a3b8;
        font-size: 0.93rem;
    }

    /* ---------- Step indicator ---------- */
    .steps { display: flex; gap: 0.55rem; margin-bottom: 1.25rem; flex-wrap: wrap; }
    .step {
        flex: 1; min-width: 130px;
        padding: 0.65rem 0.9rem;
        border-radius: 10px;
        font-size: 0.85rem;
        font-weight: 500;
        background: #131826;
        color: #64748b;
        border: 1px solid #2d3548;
        text-align: center;
        transition: all 0.15s ease;
    }
    .step.active {
        background: linear-gradient(135deg, #06b6d4, #818cf8);
        color: white;
        border-color: transparent;
        box-shadow: 0 4px 16px -4px rgba(129, 140, 248, 0.5);
    }
    .step.done {
        background: rgba(129, 140, 248, 0.08);
        color: #a5b4fc;
        border-color: rgba(129, 140, 248, 0.3);
    }
    .step .num { display: inline-block; margin-right: 0.35rem; opacity: 0.75; }

    /* ---------- Feature cards ---------- */
    .features { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 1rem; margin: 1rem 0 1.5rem 0; }
    .card {
        background: #131826;
        border: 1px solid #2d3548;
        border-radius: 12px;
        padding: 1.4rem;
        transition: all 0.2s ease;
        position: relative;
    }
    .card:hover {
        border-color: rgba(129, 140, 248, 0.6);
        transform: translateY(-2px);
        box-shadow: 0 8px 24px -8px rgba(129, 140, 248, 0.35);
    }
    .card .step-tag {
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.12em;
        margin-bottom: 0.55rem;
        background: linear-gradient(135deg, #06b6d4, #818cf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    .card h4 { margin: 0 0 0.35rem 0; color: #f1f5f9; font-size: 1rem; font-weight: 600; }
    .card p { margin: 0; color: #94a3b8; font-size: 0.85rem; line-height: 1.55; }

    /* ---------- Metric polish ---------- */
    [data-testid="stMetricValue"] { font-size: 1.7rem; font-weight: 700; color: #f1f5f9; }
    [data-testid="stMetricLabel"] { color: #94a3b8; font-weight: 500; }
    div[data-testid="stMetric"] {
        background: #131826;
        padding: 1rem 1.15rem;
        border-radius: 12px;
        border: 1px solid #2d3548;
    }

    /* ---------- Buttons ---------- */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #06b6d4, #818cf8);
        border: none;
        font-weight: 600;
        box-shadow: 0 4px 14px -4px rgba(129, 140, 248, 0.4);
    }
    .stButton > button[kind="primary"]:hover {
        box-shadow: 0 6px 20px -4px rgba(129, 140, 248, 0.6);
        transform: translateY(-1px);
    }

    /* ---------- Tabs ---------- */
    .stTabs [data-baseweb="tab-list"] { gap: 0.4rem; border-bottom: 1px solid #1e2433; }
    .stTabs [data-baseweb="tab"] { font-weight: 500; }
    .stTabs [aria-selected="true"] { color: #a5b4fc !important; }

    /* ---------- File uploader ---------- */
    [data-testid="stFileUploaderDropzone"] {
        background: #131826;
        border: 2px dashed #2d3548;
        transition: all 0.15s ease;
    }
    [data-testid="stFileUploaderDropzone"]:hover {
        border-color: #818cf8;
        background: #161c2e;
    }

    /* ---------- Bordered containers ---------- */
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: #2d3548 !important;
        background: #0f1422;
    }

    /* ---------- DataFrame ---------- */
    [data-testid="stDataFrame"] { border: 1px solid #2d3548; border-radius: 10px; overflow: hidden; }
</style>
"""

STEPS = ["Upload", "Profile", "Visualize", "Clean", "Download"]


def setup(page_title: str) -> None:
    """Call once at the top of every page."""
    st.set_page_config(
        page_title=f"{page_title} | {BRAND}",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(CSS, unsafe_allow_html=True)


def hero(title: str, lead: str) -> None:
    st.markdown(
        f'<div class="hero"><h1>{title}</h1>'
        f'<p class="lead">{lead}</p></div>',
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="page-head"><h2>{title}</h2><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def step_indicator(active: int) -> None:
    """active is 1-indexed: 1=Upload, 2=Profile, 3=Visualize, 4=Clean, 5=Download."""
    items = []
    for i, name in enumerate(STEPS, start=1):
        if i < active:
            cls = "step done"
        elif i == active:
            cls = "step active"
        else:
            cls = "step"
        items.append(f'<div class="{cls}"><span class="num">{i}.</span>{name}</div>')
    st.markdown(f'<div class="steps">{"".join(items)}</div>', unsafe_allow_html=True)


def feature_cards(items: list[tuple[str, str, str]]) -> None:
    """items: list of (step-tag, title, description)."""
    cards = "".join(
        f'<div class="card"><div class="step-tag">{tag}</div>'
        f'<h4>{title}</h4><p>{desc}</p></div>'
        for tag, title, desc in items
    )
    st.markdown(f'<div class="features">{cards}</div>', unsafe_allow_html=True)
