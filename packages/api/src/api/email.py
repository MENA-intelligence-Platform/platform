"""Transactional email via Resend."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import structlog
import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined

log = structlog.get_logger()

_TEMPLATES_DIR = Path(__file__).parents[4] / "sales" / "templates"


def _render(variant: str, context: dict[str, Any]) -> dict[str, str]:
    import re

    path = _TEMPLATES_DIR / f"{variant}.md"
    if not path.exists():
        raise FileNotFoundError(f"Email template not found: {path}")

    raw = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.+?)\n---\n", raw, re.DOTALL)
    if not match:
        raise ValueError(f"No frontmatter in {path}")

    frontmatter = yaml.safe_load(match.group(1))
    body_src = raw[match.end():]

    env = Environment(
        loader=FileSystemLoader(str(_TEMPLATES_DIR)),
        variable_start_string="{{",
        variable_end_string="}}",
        undefined=StrictUndefined,
        keep_trailing_newline=True,
    )
    subject = env.from_string(frontmatter.get("subject", "")).render(**context)
    body = env.from_string(body_src).render(**context)
    return {"subject": subject, "body": body}


def send_purchase_confirmation(
    to_email: str,
    first_name: str,
    report_title: str,
    report_pages: int,
    download_url: str,
    order_id: str,
    purchase_date: str,
    amount_cents: int,
) -> None:
    ctx = {
        "firstName": first_name,
        "reportTitle": report_title,
        "reportPages": str(report_pages),
        "downloadUrl": download_url,
        "orderId": order_id,
        "purchaseDate": purchase_date,
        "amount": str(amount_cents // 100),
        "dashboardUrl": f"{os.getenv('NEXT_PUBLIC_BASE_URL', 'https://maghrebinsights.co')}/dashboard",
        "senderName": "The Maghreb Insights Team",
    }
    _dispatch("purchase_confirmation", to_email, ctx)


def send_sample_delivery(
    to_email: str,
    first_name: str,
    report_title: str,
    report_pages: int,
    report_slug: str,
    sample_url: str,
    highlights: str,
) -> None:
    base = os.getenv("NEXT_PUBLIC_BASE_URL", "https://maghrebinsights.co")
    ctx = {
        "firstName": first_name,
        "reportTitle": report_title,
        "reportPages": str(report_pages),
        "reportUrl": f"{base}/reports/{report_slug}",
        "reportHighlights": highlights,
        "sampleUrl": sample_url,
    }
    _dispatch("sample_delivery", to_email, ctx)


def send_subscription_welcome(
    to_email: str,
    first_name: str,
    subscription_id: str,
    start_date: str,
    next_billing_date: str,
    billing_portal_url: str,
    focus_region: str = "MENA",
) -> None:
    base = os.getenv("NEXT_PUBLIC_BASE_URL", "https://maghrebinsights.co")
    ctx = {
        "firstName": first_name,
        "subscriptionId": subscription_id,
        "startDate": start_date,
        "nextBillingDate": next_billing_date,
        "billingPortalUrl": billing_portal_url,
        "cancelUrl": f"{base}/dashboard",
        "focusRegion": focus_region,
        "recommendation1": "Tunisia Consumer Spending & HBS 2022",
        "recommendation2": "Tunisia Labor Market & Employment 2023",
        "recommendation3": "Morocco Household Consumption Survey 2022",
        "recommendation4": "Egypt Labor Force Survey 2023",
        "senderName": "The Maghreb Insights Team",
    }
    _dispatch("subscription_welcome", to_email, ctx)


def _dispatch(variant: str, to: str, context: dict[str, Any]) -> None:
    api_key = os.getenv("RESEND_API_KEY")
    if not api_key:
        log.warning("email.skipped_no_api_key", variant=variant, to=to)
        return

    try:
        import resend  # type: ignore[import]

        resend.api_key = api_key
        rendered = _render(variant, context)

        resend.Emails.send({
            "from": os.getenv("RESEND_FROM", "team@maghrebinsights.co"),
            "to": [to],
            "subject": rendered["subject"],
            "text": rendered["body"],
        })
        log.info("email.sent", variant=variant, to=to)
    except Exception as exc:  # noqa: BLE001
        log.error("email.failed", variant=variant, to=to, error=str(exc))
        # Never raise — email failure should never break order fulfillment
