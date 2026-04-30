"""Render email templates from sales/templates/*.md with Jinja2."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined


_SALES_DIR = Path(__file__).parents[4] / "sales"
_TEMPLATES_DIR = _SALES_DIR / "templates"

_FRONTMATTER_RE = re.compile(r"^---\n(.+?)\n---\n", re.DOTALL)


def _load_template(variant: str) -> tuple[dict[str, Any], str]:
    """Return (frontmatter_dict, body_template_string) for a template variant."""
    path = _TEMPLATES_DIR / f"{variant}.md"
    if not path.exists():
        raise FileNotFoundError(f"Template not found: {path}")
    raw = path.read_text(encoding="utf-8")
    match = _FRONTMATTER_RE.match(raw)
    if not match:
        raise ValueError(f"No YAML frontmatter found in {path}")
    frontmatter: dict[str, Any] = yaml.safe_load(match.group(1))
    body = raw[match.end():]
    return frontmatter, body


def render_email(variant: str, context: dict[str, Any]) -> dict[str, str]:
    """
    Render an email template.

    Returns dict with keys: subject, preview_text, body (Markdown).
    """
    frontmatter, body_template = _load_template(variant)

    env = Environment(
        loader=FileSystemLoader(str(_TEMPLATES_DIR)),
        variable_start_string="{{",
        variable_end_string="}}",
        undefined=StrictUndefined,
        keep_trailing_newline=True,
    )

    # Render subject and body via Jinja2
    subject = env.from_string(frontmatter.get("subject", "")).render(**context)
    preview = env.from_string(frontmatter.get("preview_text", "")).render(**context)
    body = env.from_string(body_template).render(**context)

    return {"subject": subject, "preview_text": preview, "body": body}
