"""Theme helpers for the Streamlit interface."""

import streamlit as st

_APP_CSS = """
<style>
    :root {
        --apl-bg: #f7f8f5;
        --apl-surface: #ffffff;
        --apl-border: #dfe5df;
        --apl-text: #17201a;
        --apl-muted: #647067;
        --apl-accent: #0f766e;
        --apl-accent-soft: #dff7f3;
        --apl-warning: #a16207;
        --apl-warning-bg: #fff7df;
        --apl-error: #b42318;
        --apl-error-bg: #fff1f0;
        --apl-success: #047857;
        --apl-success-bg: #e8f7ef;
    }

    .stApp {
        background: var(--apl-bg);
        color: var(--apl-text);
    }

    div[data-testid="stSidebar"] {
        background: #eef3ee;
        border-right: 1px solid var(--apl-border);
    }

    .block-container {
        padding-top: 2.25rem;
        padding-bottom: 3rem;
        max-width: 1180px;
    }

    h1, h2, h3 {
        letter-spacing: 0;
        color: var(--apl-text);
    }

    .apl-eyebrow {
        color: var(--apl-accent);
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 0.35rem;
    }

    .apl-lede {
        color: var(--apl-muted);
        font-size: 1.02rem;
        line-height: 1.55;
        max-width: 760px;
        margin-top: -0.35rem;
    }

    .apl-card {
        background: var(--apl-surface);
        border: 1px solid var(--apl-border);
        border-radius: 8px;
        padding: 1rem;
        box-shadow: 0 1px 2px rgba(23, 32, 26, 0.04);
    }

    .apl-metric-card {
        min-height: 118px;
    }

    .apl-metric-label {
        color: var(--apl-muted);
        font-size: 0.82rem;
        font-weight: 650;
        margin-bottom: 0.4rem;
    }

    .apl-metric-value {
        color: var(--apl-text);
        font-size: 1.55rem;
        font-weight: 760;
        line-height: 1.2;
    }

    .apl-metric-caption {
        color: var(--apl-muted);
        font-size: 0.82rem;
        margin-top: 0.45rem;
    }

    .apl-banner {
        border-radius: 8px;
        border: 1px solid var(--apl-border);
        padding: 0.85rem 1rem;
        margin: 0.75rem 0 1rem 0;
    }

    .apl-banner-warning {
        background: var(--apl-warning-bg);
        border-color: #f1d48a;
        color: #5f3b00;
    }

    .apl-banner-info {
        background: var(--apl-accent-soft);
        border-color: #a7e4dc;
        color: #134e4a;
    }

    .apl-banner-success {
        background: var(--apl-success-bg);
        border-color: #a8dec2;
        color: #064e3b;
    }

    .apl-banner-error {
        background: var(--apl-error-bg);
        border-color: #ffc9c3;
        color: var(--apl-error);
    }

    .apl-section {
        margin-top: 1.65rem;
        margin-bottom: 0.7rem;
    }

    .apl-section h2 {
        font-size: 1.15rem;
        margin-bottom: 0.15rem;
    }

    .apl-section p {
        color: var(--apl-muted);
        margin-top: 0;
    }

    .apl-empty {
        text-align: left;
        padding: 1.25rem;
    }

    .apl-empty strong {
        color: var(--apl-text);
        font-size: 1.05rem;
    }

    .apl-small {
        color: var(--apl-muted);
        font-size: 0.84rem;
    }
</style>
"""


def configure_page(title: str) -> None:
    """Configure a Streamlit page and apply the shared theme."""
    st.set_page_config(
        page_title=title,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    apply_theme()


def apply_theme() -> None:
    """Inject shared CSS for the product UI."""
    st.markdown(_APP_CSS, unsafe_allow_html=True)
