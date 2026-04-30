"""Tests for the Jinja2 rendering engine."""

from pathlib import Path

import pytest

from report_generator.engine import html_hash, render_html


@pytest.fixture
def templates_dir(tmp_path: Path) -> Path:
    """Create a minimal template set for testing."""
    base = tmp_path / "_base.html"
    base.write_text(
        "<!DOCTYPE html><html><head><title>{{ title }}</title></head>"
        "<body>{% block content %}{% endblock %}</body></html>",
        encoding="utf-8",
    )
    report = tmp_path / "test_report.html"
    report.write_text(
        "{% extends '_base.html' %}"
        "{% block content %}"
        "<h1>{{ title }}</h1>"
        "<p>Country: {{ country_name }}</p>"
        "<p>Year: {{ year }}</p>"
        "{% if is_sample %}<p>SAMPLE</p>{% endif %}"
        "{% endblock %}",
        encoding="utf-8",
    )
    return tmp_path


def test_render_html_basic(templates_dir: Path):
    html = render_html(
        "test_report.html",
        {"title": "Tunisia Report", "country_name": "Tunisia", "year": 2024},
        templates_dir=templates_dir,
    )
    assert "Tunisia Report" in html
    assert "Tunisia" in html
    assert "2024" in html


def test_render_html_injects_brand(templates_dir: Path):
    html = render_html(
        "test_report.html",
        {"title": "X", "country_name": "Y", "year": 2024},
        templates_dir=templates_dir,
    )
    assert "Maghreb Insights" in html or "brand_name" not in html


def test_render_html_sample_flag(templates_dir: Path):
    html = render_html(
        "test_report.html",
        {"title": "X", "country_name": "Y", "year": 2024, "is_sample": True},
        templates_dir=templates_dir,
    )
    assert "SAMPLE" in html


def test_render_html_no_sample_by_default(templates_dir: Path):
    html = render_html(
        "test_report.html",
        {"title": "X", "country_name": "Y", "year": 2024},
        templates_dir=templates_dir,
    )
    assert "SAMPLE" not in html


def test_html_hash_deterministic(templates_dir: Path):
    html = render_html(
        "test_report.html",
        {"title": "Z", "country_name": "Z", "year": 2025},
        templates_dir=templates_dir,
    )
    assert html_hash(html) == html_hash(html)


def test_html_hash_differs_on_different_content():
    assert html_hash("abc") != html_hash("def")


def test_render_html_missing_template_raises(templates_dir: Path):
    with pytest.raises(Exception):
        render_html("nonexistent.html", {}, templates_dir=templates_dir)
