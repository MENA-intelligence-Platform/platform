"""Template rendering engine — Jinja2 → HTML → WeasyPrint PDF."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape

from .brand import BRAND_DOMAIN, BRAND_NAME

_DEFAULT_TEMPLATES_DIR = Path(
    os.environ.get("REPORT_TEMPLATES_DIR", "./reports/templates")
)


def _get_env(templates_dir: Path) -> Environment:
    return Environment(
        loader=FileSystemLoader(str(templates_dir)),
        autoescape=select_autoescape(["html", "xml"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )


def render_html(
    template_name: str,
    context: dict[str, Any],
    templates_dir: Path = _DEFAULT_TEMPLATES_DIR,
) -> str:
    """Render a Jinja2 template to HTML string."""
    env = _get_env(templates_dir)
    template = env.get_template(template_name)
    return template.render(
        brand_name=BRAND_NAME,
        brand_domain=BRAND_DOMAIN,
        **context,
    )


def render_pdf(
    template_name: str,
    context: dict[str, Any],
    output_path: Path,
    templates_dir: Path = _DEFAULT_TEMPLATES_DIR,
    sample: bool = False,
) -> Path:
    """
    Render a report template to PDF.
    sample=True: 8-page cap + diagonal watermark + buy CTA.
    """
    if sample:
        context = {**context, "is_sample": True}

    html = render_html(template_name, context, templates_dir)

    try:
        from weasyprint import HTML

        HTML(string=html, base_url=str(templates_dir)).write_pdf(str(output_path))
    except ImportError:
        output_path.write_text(html, encoding="utf-8")
        output_path = output_path.with_suffix(".html")

    return output_path


def html_hash(html: str) -> str:
    return hashlib.sha256(html.encode()).hexdigest()
