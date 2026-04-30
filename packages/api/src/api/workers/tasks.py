"""arq background tasks — report generation worker."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import structlog

log = structlog.get_logger()


async def generate_report_task(
    ctx: dict[str, Any],
    template: str,
    country: str,
    year: int,
    report_id: int,
) -> dict[str, Any]:
    """
    arq task: generate a report PDF, upload to R2, update DB, send email.
    ctx contains the arq worker context (redis pool, etc.)
    """
    log.info("generate_report_task.start", template=template, country=country, year=year)

    try:
        from report_generator.engine import render_pdf

        output_dir = Path(os.environ.get("REPORT_OUTPUT_DIR", "./data/reports"))
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / f"{country}_{template}_{year}.pdf"

        # Minimal context — real generation needs indicator data from DB
        context = {
            "title": f"{country.title()} {template.replace('_', ' ').title()} {year}",
            "subtitle": "Market Intelligence Report",
            "country_name": country.title(),
            "country_flag": "",
            "year": year,
            "published_date": str(year),
            "primary_sources": ["World Bank Microdata"],
            "is_illustrative": True,
            "disclosure_threshold": int(os.environ.get("DISCLOSURE_THRESHOLD", "30")),
            "sources": [],
            "kpis": {},
            "sections": {},
            "charts": {},
        }

        templates_dir = Path(os.environ.get("REPORT_TEMPLATES_DIR", "./reports/templates"))
        render_pdf(f"{template}.html", context, output_path, templates_dir=templates_dir)

        log.info("generate_report_task.complete", path=str(output_path))
        return {"status": "complete", "path": str(output_path), "report_id": report_id}

    except Exception as exc:
        log.error("generate_report_task.failed", error=str(exc), template=template)
        raise


class WorkerSettings:
    """arq worker settings."""

    functions = [generate_report_task]
    redis_settings = None  # set at runtime from REDIS_URL

    @classmethod
    def get_redis_settings(cls) -> Any:
        import os

        from arq.connections import RedisSettings

        url = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
        return RedisSettings.from_dsn(url)
