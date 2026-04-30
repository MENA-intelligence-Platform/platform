"""Chart library — all return SVG strings, all use brand palette."""

from __future__ import annotations

import io
from typing import Optional

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .brand import CHART_PALETTE, MATPLOTLIB_SEED, NAVY

matplotlib.use("Agg")
matplotlib.rcParams.update({
    "figure.dpi": 150,
    "font.family": "sans-serif",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "grid.color": "#e9ecef",
    "svg.hashsalt": "maghreb-insights",  # deterministic clip-path IDs
})


def _to_svg(fig: plt.Figure) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="svg", bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    svg = buf.read().decode("utf-8")
    # Strip embedded timestamp so output is deterministic across runs
    import re
    svg = re.sub(r"<dc:date>.*?</dc:date>", "<dc:date></dc:date>", svg)
    return svg


def _seed() -> None:
    np.random.seed(MATPLOTLIB_SEED)


def bar_horizontal(
    labels: list[str],
    values: list[float],
    title: str = "",
    xlabel: str = "",
    source_caption: str = "",
    sample_note: str = "",
    color: str = CHART_PALETTE[0],
    figsize: tuple[float, float] = (8, 4),
) -> str:
    """Horizontal bar chart."""
    _seed()
    fig, ax = plt.subplots(figsize=figsize)
    y_pos = range(len(labels))
    bars = ax.barh(list(y_pos), values, color=color, alpha=0.85)
    ax.set_yticks(list(y_pos))
    ax.set_yticklabels(labels)
    ax.set_xlabel(xlabel)
    if title:
        ax.set_title(title, color=NAVY, fontweight="bold", pad=10)
    for bar, val in zip(bars, values):
        ax.text(
            bar.get_width() + max(values) * 0.01,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.1f}",
            va="center", fontsize=8,
        )
    _add_caption(fig, source_caption, sample_note)
    return _to_svg(fig)


def column_stacked(
    categories: list[str],
    series: dict[str, list[float]],
    title: str = "",
    ylabel: str = "",
    source_caption: str = "",
    sample_note: str = "",
    figsize: tuple[float, float] = (9, 5),
) -> str:
    """Stacked column chart."""
    _seed()
    fig, ax = plt.subplots(figsize=figsize)
    x = np.arange(len(categories))
    bottoms = np.zeros(len(categories))
    for i, (label, vals) in enumerate(series.items()):
        color = CHART_PALETTE[i % len(CHART_PALETTE)]
        ax.bar(x, vals, bottom=bottoms, label=label, color=color, alpha=0.85)
        bottoms += np.array(vals)
    ax.set_xticks(x)
    ax.set_xticklabels(categories, rotation=30, ha="right")
    ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title, color=NAVY, fontweight="bold", pad=10)
    ax.legend(loc="upper right", fontsize=8)
    _add_caption(fig, source_caption, sample_note)
    return _to_svg(fig)


def line_with_band(
    x: list[float | int],
    y: list[float],
    y_lower: Optional[list[float]] = None,
    y_upper: Optional[list[float]] = None,
    title: str = "",
    xlabel: str = "",
    ylabel: str = "",
    source_caption: str = "",
    sample_note: str = "",
    color: str = CHART_PALETTE[0],
    figsize: tuple[float, float] = (9, 4),
) -> str:
    """Line chart with optional confidence band."""
    _seed()
    fig, ax = plt.subplots(figsize=figsize)
    ax.plot(x, y, color=color, linewidth=2)
    if y_lower and y_upper:
        ax.fill_between(x, y_lower, y_upper, alpha=0.15, color=color)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title, color=NAVY, fontweight="bold", pad=10)
    _add_caption(fig, source_caption, sample_note)
    return _to_svg(fig)


def donut(
    labels: list[str],
    values: list[float],
    title: str = "",
    source_caption: str = "",
    sample_note: str = "",
    figsize: tuple[float, float] = (6, 6),
) -> str:
    """Donut chart."""
    _seed()
    fig, ax = plt.subplots(figsize=figsize)
    colors = CHART_PALETTE[: len(labels)]
    wedges, texts, autotexts = ax.pie(
        values,
        labels=labels,
        colors=colors,
        autopct="%1.1f%%",
        pctdistance=0.8,
        wedgeprops={"width": 0.5},
        startangle=90,
    )
    for autotext in autotexts:
        autotext.set_fontsize(8)
    if title:
        ax.set_title(title, color=NAVY, fontweight="bold", pad=10)
    _add_caption(fig, source_caption, sample_note)
    return _to_svg(fig)


def heatmap_segment(
    data: pd.DataFrame,
    title: str = "",
    fmt: str = ".1f",
    source_caption: str = "",
    sample_note: str = "",
    figsize: tuple[float, float] = (10, 6),
) -> str:
    """Heatmap of a segment × indicator matrix."""
    import seaborn as sns

    _seed()
    fig, ax = plt.subplots(figsize=figsize)
    cmap = sns.diverging_palette(220, 20, as_cmap=True)
    sns.heatmap(
        data,
        annot=True,
        fmt=fmt,
        cmap=cmap,
        linewidths=0.5,
        ax=ax,
        cbar_kws={"shrink": 0.8},
    )
    if title:
        ax.set_title(title, color=NAVY, fontweight="bold", pad=10)
    plt.tight_layout()
    _add_caption(fig, source_caption, sample_note)
    return _to_svg(fig)


def choropleth_country(
    country_values: dict[str, float],
    title: str = "",
    source_caption: str = "",
    sample_note: str = "",
    figsize: tuple[float, float] = (8, 6),
) -> str:
    """
    Simple bar chart standing in for a choropleth when geopandas not available.
    Full choropleth requires geopandas + a MENA shapefile — log as upgrade path.
    """
    labels = list(country_values.keys())
    values = list(country_values.values())
    return bar_horizontal(
        labels, values, title=title,
        source_caption=source_caption, sample_note=sample_note,
        figsize=figsize,
    )


def _add_caption(fig: plt.Figure, source_caption: str, sample_note: str) -> None:
    parts = []
    if source_caption:
        parts.append(f"Source: {source_caption}")
    if sample_note:
        parts.append(f"n={sample_note}")
    if parts:
        fig.text(
            0.5, -0.02, " | ".join(parts),
            ha="center", va="top",
            fontsize=7, color="#6c757d",
            transform=fig.transFigure,
        )
