"""Reusable Streamlit UI components."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from html import escape
from typing import Literal

import pandas as pd
import streamlit as st

from ai_portfolio_lab.ui.copy import EmptyStateCopy

MetricValueStyle = Literal["text", "number", "currency", "percent", "ratio", "integer"]
Tone = Literal["neutral", "info", "success", "warning", "error"]


@dataclass(frozen=True)
class MetricCard:
    """Display data for a compact metric card."""

    label: str
    value: str
    caption: str = ""
    tone: Tone = "neutral"


def format_card_value(
    value: str | float | int,
    *,
    style: MetricValueStyle = "text",
    signed: bool = False,
) -> str:
    """Format a value for metric-card display."""
    if isinstance(value, str):
        return value

    numeric = float(value)
    prefix = "+" if signed and numeric > 0 else ""
    if style == "currency":
        sign = "-" if numeric < 0 else prefix
        return f"{sign}${abs(numeric):,.2f}"
    if style == "percent":
        return f"{prefix}{numeric:.2%}"
    if style == "ratio":
        return f"{prefix}{numeric:.2f}"
    if style == "integer":
        return f"{prefix}{numeric:,.0f}"
    if style == "number":
        return f"{prefix}{numeric:,.2f}"
    return str(value)


def tone_for_signed_value(
    value: float,
    *,
    positive_is_good: bool = True,
) -> Tone:
    """Return a visual tone for a signed numeric value."""
    if value == 0:
        return "neutral"
    is_good = value > 0 if positive_is_good else value < 0
    return "success" if is_good else "error"


def metric_card(
    label: str,
    value: str | float | int,
    *,
    style: MetricValueStyle = "text",
    caption: str = "",
    signed: bool = False,
    tone: Tone = "neutral",
) -> MetricCard:
    """Build a metric-card model."""
    return MetricCard(
        label=label,
        value=format_card_value(value, style=style, signed=signed),
        caption=caption,
        tone=tone,
    )


def render_page_header(
    *,
    title: str,
    eyebrow: str,
    body: str,
) -> None:
    """Render a consistent page header."""
    st.markdown(
        f"""
        <div class="apl-eyebrow">{escape(eyebrow)}</div>
        <h1>{escape(title)}</h1>
        <p class="apl-lede">{escape(body)}</p>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str, body: str = "") -> None:
    """Render a compact section header."""
    body_html = f"<p>{escape(body)}</p>" if body else ""
    st.markdown(
        f"""
        <div class="apl-section">
            <h2>{escape(title)}</h2>
            {body_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_banner(kind: Tone, title: str, body: str) -> None:
    """Render a themed status banner."""
    banner_kind = "info" if kind == "neutral" else kind
    st.markdown(
        f"""
        <div class="apl-banner apl-banner-{banner_kind}">
            <strong>{escape(title)}</strong><br />
            <span>{escape(body)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state(empty_state: EmptyStateCopy) -> None:
    """Render a helpful empty state."""
    st.markdown(
        f"""
        <div class="apl-card apl-empty">
            <strong>{escape(empty_state.title)}</strong>
            <p>{escape(empty_state.body)}</p>
            <span class="apl-small">{escape(empty_state.action)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metric_cards(cards: Sequence[MetricCard], columns: int = 4) -> None:
    """Render metric cards in a responsive column grid."""
    if not cards:
        return

    grid = st.columns(min(columns, len(cards)))
    for index, card in enumerate(cards):
        with grid[index % len(grid)]:
            render_metric_card(card)


def render_metric_card(card: MetricCard) -> None:
    """Render a single metric card."""
    tone_class = f" apl-banner-{card.tone}" if card.tone != "neutral" else ""
    caption = (
        f'<div class="apl-metric-caption">{escape(card.caption)}</div>'
        if card.caption
        else ""
    )
    st.markdown(
        f"""
        <div class="apl-card apl-metric-card{tone_class}">
            <div class="apl-metric-label">{escape(card.label)}</div>
            <div class="apl-metric-value">{escape(card.value)}</div>
            {caption}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_workflow_cards(steps: Sequence[tuple[str, str]]) -> None:
    """Render compact workflow cards."""
    if not steps:
        return
    columns = st.columns(min(4, len(steps)))
    for index, (title, body) in enumerate(steps):
        with columns[index % len(columns)]:
            st.markdown(
                f"""
                <div class="apl-card">
                    <strong>{escape(title)}</strong>
                    <p class="apl-small">{escape(body)}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )


def settings_summary_frame(
    *,
    symbols: Sequence[str],
    start_date: object,
    end_date: object,
    weights: Mapping[str, float],
) -> pd.DataFrame:
    """Build a compact settings summary table."""
    weight_text = ", ".join(
        f"{asset}: {weight:.2%}" for asset, weight in weights.items()
    )
    return pd.DataFrame(
        {
            "Setting": ["Assets", "Date range", "Target weights"],
            "Value": [
                ", ".join(symbols),
                f"{start_date} to {end_date}",
                weight_text,
            ],
        }
    )


def weight_summary_card(weights_percent: Mapping[str, float]) -> MetricCard:
    """Build a metric card summarizing current weight inputs."""
    total = sum(float(value) for value in weights_percent.values())
    tone: Tone = "success" if abs(total - 100.0) < 1e-6 else "warning"
    caption = "Ready to save" if tone == "success" else "Weights should total 100%"
    return metric_card(
        "Weight total",
        total / 100.0,
        style="percent",
        caption=caption,
        tone=tone,
    )
