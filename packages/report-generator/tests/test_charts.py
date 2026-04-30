"""Tests for the chart library — each function must return valid SVG."""

import pandas as pd
import pytest

from report_generator.charts import (
    bar_horizontal,
    column_stacked,
    donut,
    heatmap_segment,
    line_with_band,
)


def _is_svg(s: str) -> bool:
    return "<svg" in s and "</svg>" in s


def test_bar_horizontal_returns_svg():
    svg = bar_horizontal(
        labels=["Food", "Housing", "Health"],
        values=[45.0, 20.0, 8.0],
        title="Spending Shares",
        source_caption="INS Tunisia HBS 2021",
        sample_note="2,450",
    )
    assert _is_svg(svg)


def test_bar_horizontal_empty_labels():
    svg = bar_horizontal(labels=[], values=[])
    assert _is_svg(svg)


def test_column_stacked_returns_svg():
    svg = column_stacked(
        categories=["Q1", "Q2", "Q3", "Q4", "Q5"],
        series={
            "Food": [55, 50, 45, 38, 30],
            "Housing": [15, 17, 18, 20, 22],
        },
        title="Spending by Quintile",
    )
    assert _is_svg(svg)


def test_line_with_band_returns_svg():
    svg = line_with_band(
        x=[2018, 2019, 2020, 2021],
        y=[42.0, 43.5, 40.0, 41.2],
        y_lower=[39.0, 41.0, 37.5, 38.5],
        y_upper=[45.0, 46.0, 42.5, 43.9],
        title="Account Ownership Over Time",
    )
    assert _is_svg(svg)


def test_line_with_band_no_band():
    svg = line_with_band(x=[1, 2, 3], y=[10.0, 11.0, 12.0])
    assert _is_svg(svg)


def test_donut_returns_svg():
    svg = donut(
        labels=["Banked", "Unbanked"],
        values=[41.6, 58.4],
        title="Financial Account Ownership",
    )
    assert _is_svg(svg)


def test_heatmap_segment_returns_svg():
    df = pd.DataFrame(
        {
            "Q1": [0.32, 0.20],
            "Q2": [0.45, 0.30],
            "Q3": [0.58, 0.42],
            "Q4": [0.70, 0.55],
            "Q5": [0.82, 0.68],
        },
        index=["Male", "Female"],
    )
    svg = heatmap_segment(df, title="Account Ownership by Gender × Quintile")
    assert _is_svg(svg)


def test_charts_are_deterministic():
    kwargs = dict(labels=["A", "B", "C"], values=[1.0, 2.0, 3.0])
    svg1 = bar_horizontal(**kwargs)
    svg2 = bar_horizontal(**kwargs)
    assert svg1 == svg2
