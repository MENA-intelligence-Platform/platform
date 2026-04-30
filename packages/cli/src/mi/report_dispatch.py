"""Generate a watermarked sample and dispatch via Resend."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

from rich.console import Console

console = Console()

_CATALOG: dict[str, dict[str, str]] = {
    "tunisia-consumer-spending-2022": {
        "title": "Tunisia Consumer Spending & Household Budget Survey 2022",
        "pages": "68",
        "url": "https://maghrebinsights.co/reports/tunisia-consumer-spending-2022",
        "highlights": (
            "- Spending by category across 24 governorates\n"
            "- Income decile breakdown (bottom 20% to top 20%)\n"
            "- Urban vs rural household expenditure splits\n"
            "- Digital readiness & mobile payment penetration\n"
            "- Key implications for market entry strategy"
        ),
    },
    "tunisia-labor-market-2023": {
        "title": "Tunisia Labor Market & Employment Outlook 2023",
        "pages": "72",
        "url": "https://maghrebinsights.co/reports/tunisia-labor-market-2023",
        "highlights": (
            "- Employment rate by region, gender, and age cohort\n"
            "- Formal vs informal sector split by governorate\n"
            "- Youth unemployment deep-dive (15–29)\n"
            "- Wage distribution and labor cost benchmarks\n"
            "- LFP by gender × industry sector"
        ),
    },
    "tunisia-digital-financial-inclusion-2023": {
        "title": "Tunisia Digital & Financial Inclusion Index 2023",
        "pages": "61",
        "url": "https://maghrebinsights.co/reports/tunisia-digital-financial-inclusion-2023",
        "highlights": (
            "- Banking penetration by region and income segment\n"
            "- Mobile money adoption and digital payment usage\n"
            "- Unbanked population profile and fintech opportunity\n"
            "- Cross-country comparison: TN vs MA vs EG vs JO\n"
            "- Regulatory environment and market access notes"
        ),
    },
}


def dispatch_sample(
    recipient_email: str,
    recipient_name: str,
    report_slug: str,
    dry_run: bool = False,
) -> None:
    meta = _CATALOG.get(report_slug)
    if not meta:
        console.print(f"[red]Unknown report slug: {report_slug}[/red]")
        console.print(f"Available: {', '.join(_CATALOG)}")
        return

    # Try to generate a real sample PDF via report-generator if available
    sample_path = _generate_sample_pdf(report_slug)

    context = {
        "firstName": recipient_name,
        "reportTitle": meta["title"],
        "reportPages": meta["pages"],
        "reportUrl": meta["url"],
        "reportHighlights": meta["highlights"],
        "sampleUrl": meta["url"] + "#preview",  # fallback to web preview
        "senderName": os.getenv("SENDER_NAME", "The Maghreb Insights Team"),
    }

    from mi.email_renderer import render_email
    email = render_email("sample_delivery", context)

    console.print(f"\n[bold]Subject:[/bold] {email['subject']}")
    console.print(f"[dim]To:[/dim] {recipient_email}")
    console.print(f"\n{email['body'][:500]}…\n")

    if dry_run:
        console.print("[yellow]DRY RUN — email not sent.[/yellow]")
        return

    _send_sample_email(
        to=recipient_email,
        subject=email["subject"],
        body=email["body"],
        attachment_path=sample_path,
    )


def _generate_sample_pdf(report_slug: str) -> Path | None:
    """Attempt to generate a sample PDF via the report-generator package."""
    try:
        from report_generator.engine import render_pdf  # type: ignore[import]

        template_map = {
            "tunisia-consumer-spending-2022": "consumer_spending_v1",
            "tunisia-labor-market-2023": "labor_market_v1",
            "tunisia-digital-financial-inclusion-2023": "digital_financial_inclusion_v1",
        }
        template = template_map.get(report_slug)
        if not template:
            return None

        tmp = tempfile.mktemp(suffix=".pdf")
        render_pdf(
            template_name=template,
            context={"country": "Tunisia", "year": 2022, "is_sample": True},
            output_path=tmp,
            sample=True,
        )
        console.print(f"[green]Generated sample PDF: {tmp}[/green]")
        return Path(tmp)
    except Exception:  # noqa: BLE001
        console.print("[dim]report-generator not available — using web preview link[/dim]")
        return None


def _send_sample_email(
    to: str,
    subject: str,
    body: str,
    attachment_path: Path | None,
) -> None:
    import resend

    api_key = os.getenv("RESEND_API_KEY")
    if not api_key:
        console.print("[red]RESEND_API_KEY not set — cannot send[/red]")
        return

    resend.api_key = api_key
    from_addr = os.getenv("RESEND_FROM", "team@maghrebinsights.co")

    params: dict = {
        "from": from_addr,
        "to": [to],
        "subject": subject,
        "text": body,
    }

    if attachment_path and attachment_path.exists():
        import base64
        params["attachments"] = [{
            "filename": attachment_path.name,
            "content": base64.b64encode(attachment_path.read_bytes()).decode(),
        }]

    resend.Emails.send(params)
    console.print(f"[green]Sample email sent to {to}[/green]")
