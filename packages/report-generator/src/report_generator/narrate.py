"""LLM narrative generation — structured findings → Markdown prose."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any

import anthropic

_CACHE_DIR = Path(os.environ.get("REPORT_OUTPUT_DIR", "./data/reports")) / ".narrative_cache"

_SYSTEM_PROMPT = """\
You are a senior market analyst writing sections of a professional market intelligence report
about MENA consumer markets. Your writing is:
- Clear and data-driven: every claim cites a specific number from the findings
- Concise: 150-250 words per section
- Structured: one insight per paragraph, no filler
- Precise: percentages, income figures, and growth rates are stated exactly as provided
- Audience-aware: readers are fintechs, FMCG companies, VCs, and strategy consultants

Do NOT add caveats about "the limitations of this analysis" or generic disclaimers.
Write as if you are the author of a paid $799 research report.
"""

_SECTION_PROMPT = """\
Write the {section_name} section for the report titled "{report_title}".

Country: {country}
Year: {year}
Key findings to cover (use ALL of these — cite each number exactly):
{findings_json}

Output Markdown only. No headers — start directly with the first paragraph.
"""


def _cache_key(section_name: str, findings: dict[str, Any], report_title: str, country: str, year: int) -> str:
    payload = json.dumps(
        {"section": section_name, "findings": findings, "title": report_title, "country": country, "year": year},
        sort_keys=True,
    )
    return hashlib.sha256(payload.encode()).hexdigest()[:16]


def _load_cache(key: str) -> str | None:
    path = _CACHE_DIR / f"{key}.md"
    if path.exists():
        return path.read_text(encoding="utf-8")
    return None


def _save_cache(key: str, text: str) -> None:
    _CACHE_DIR.mkdir(parents=True, exist_ok=True)
    (_CACHE_DIR / f"{key}.md").write_text(text, encoding="utf-8")


def narrate_section(
    section_name: str,
    findings: dict[str, Any],
    report_title: str,
    country: str,
    year: int,
    model: str | None = None,
    use_cache: bool = True,
) -> str:
    """
    Generate a narrative section using Claude.
    Returns Markdown. Uses file-based cache keyed on content hash for determinism.
    """
    key = _cache_key(section_name, findings, report_title, country, year)

    if use_cache:
        cached = _load_cache(key)
        if cached:
            return cached

    _model = model or os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-6")
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    prompt = _SECTION_PROMPT.format(
        section_name=section_name,
        report_title=report_title,
        country=country,
        year=year,
        findings_json=json.dumps(findings, indent=2),
    )

    message = client.messages.create(
        model=_model,
        max_tokens=600,
        system=_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )

    text: str = message.content[0].text  # type: ignore[index]

    if use_cache:
        _save_cache(key, text)

    return text
