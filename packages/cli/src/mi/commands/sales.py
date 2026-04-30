"""mi sales — outbound email and sample dispatch commands."""

from __future__ import annotations

import csv
import os
import sys
from pathlib import Path
from typing import Any

import click
import yaml
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

from mi.email_renderer import render_email

load_dotenv()
console = Console()

_SALES_DIR = Path(__file__).parents[5] / "sales"


@click.group()
def sales() -> None:
    """Outbound sales tools — email rendering and sample dispatch."""


@sales.command("send")
@click.option("--csv", "csv_path", required=True, type=click.Path(exists=True), help="Path to leads CSV file")
@click.option("--sequence", default="default", show_default=True, help="Sequence name from sequences.yaml")
@click.option("--step", default=1, show_default=True, type=int, help="Which touch step to render (1, 2, or 3)")
@click.option("--dry-run", is_flag=True, default=True, help="Render emails without sending (default: True)")
@click.option("--output", type=click.Path(), help="Write rendered emails to a JSONL file instead of printing")
def send(
    csv_path: str,
    sequence: str,
    step: int,
    dry_run: bool,
    output: str | None,
) -> None:
    """Render (and optionally send) sequence emails to a lead list.

    Production sends go via Instantly/Apollo export — this tool renders
    and previews the personalized output. Use --no-dry-run only if you
    have RESEND_API_KEY configured and understand deliverability limits.
    """
    seq = _load_sequence(sequence)
    if not seq:
        console.print(f"[red]Sequence '{sequence}' not found in sequences.yaml[/red]")
        sys.exit(1)

    touch = next((t for t in seq["touches"] if t["step"] == step), None)
    if not touch:
        console.print(f"[red]Step {step} not found in sequence '{sequence}'[/red]")
        sys.exit(1)

    template_variant = touch["template"]
    leads = _read_csv(csv_path)

    rendered: list[dict[str, Any]] = []
    errors: list[str] = []

    for lead in leads:
        ctx = _build_context(lead, touch)
        try:
            email = render_email(template_variant, ctx)
            rendered.append({"lead": lead, "email": email})
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{lead.get('email', '?')}: {exc}")

    if dry_run:
        _print_preview(rendered, sequence, step)
    else:
        _send_via_resend(rendered)

    if errors:
        console.print(f"\n[yellow]⚠ {len(errors)} render error(s):[/yellow]")
        for e in errors:
            console.print(f"  {e}")

    if output:
        import json
        Path(output).write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in rendered),
            encoding="utf-8",
        )
        console.print(f"\n[green]Written {len(rendered)} emails to {output}[/green]")


@sales.command("sample")
@click.option("--to", "recipient_email", required=True, help="Recipient email address")
@click.option("--name", "recipient_name", default="", help="Recipient first name")
@click.option("--report", "report_slug", required=True, help="Report slug (e.g. tunisia-consumer-spending-2022)")
@click.option("--dry-run", is_flag=True, default=False, help="Render email without sending")
def sample(
    recipient_email: str,
    recipient_name: str,
    report_slug: str,
    dry_run: bool,
) -> None:
    """Generate a watermarked sample PDF and email it to a prospect."""
    from mi.report_dispatch import dispatch_sample

    console.print(f"Dispatching sample for [bold]{report_slug}[/bold] → [blue]{recipient_email}[/blue]")
    dispatch_sample(
        recipient_email=recipient_email,
        recipient_name=recipient_name or recipient_email.split("@")[0].capitalize(),
        report_slug=report_slug,
        dry_run=dry_run,
    )


# ── helpers ─────────────────────────────────────────────────────────────────


def _load_sequence(name: str) -> dict[str, Any] | None:
    seq_path = _SALES_DIR / "sequences.yaml"
    if not seq_path.exists():
        return None
    data: dict[str, Any] = yaml.safe_load(seq_path.read_text())
    return data.get("sequences", {}).get(name)


def _read_csv(path: str) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _build_context(lead: dict[str, str], touch: dict[str, Any]) -> dict[str, Any]:
    """Merge lead fields with touch-level defaults."""
    ctx: dict[str, Any] = {
        "firstName": lead.get("firstName", "there"),
        "company": lead.get("company", "your company"),
        "country": lead.get("country", "MENA"),
        "sector": lead.get("sector", "your sector"),
        "sectorKeyword": lead.get("sectorKeyword", "market entry"),
        "reportSlug": lead.get("reportSlug", "tunisia-consumer-spending-2022"),
        "reportTitle": "Tunisia Consumer Spending & Household Budget Survey 2022",
        "peerCompany": "a recent client",
        "peerIndustry": lead.get("sector", "consulting"),
        "benefitOne": "Governorate-level spending breakdowns across all 24 regions",
        "benefitTwo": "Income decile analysis — bottom 20% vs top 20% spend patterns",
        "benefitThree": "Digital readiness & mobile payment penetration data",
        "senderName": os.getenv("SENDER_NAME", "The Maghreb Insights Team"),
    }
    # touch-level defaults override (e.g. pe_focused sets sectorKeyword)
    for field_spec in touch.get("personalization_fields", []):
        if isinstance(field_spec, dict):
            ctx.update(field_spec)
    return ctx


def _print_preview(rendered: list[dict[str, Any]], sequence: str, step: int) -> None:
    console.print(f"\n[bold]Sequence:[/bold] {sequence}  [bold]Step:[/bold] {step}  [bold]Count:[/bold] {len(rendered)}\n")
    for item in rendered[:3]:
        lead = item["lead"]
        email = item["email"]
        console.rule(f"[dim]{lead.get('email', '')}[/dim]")
        console.print(f"[bold]Subject:[/bold] {email['subject']}")
        console.print(f"[dim]Preview:[/dim] {email['preview_text']}")
        console.print()
        console.print(email["body"][:400] + "…" if len(email["body"]) > 400 else email["body"])
        console.print()
    if len(rendered) > 3:
        console.print(f"[dim]… and {len(rendered) - 3} more. Use --output to save all.[/dim]")


def _send_via_resend(rendered: list[dict[str, Any]]) -> None:
    import resend

    api_key = os.getenv("RESEND_API_KEY")
    if not api_key:
        console.print("[red]RESEND_API_KEY not set — aborting live send[/red]")
        sys.exit(1)

    resend.api_key = api_key
    from_addr = os.getenv("RESEND_FROM", "team@maghrebinsights.co")
    sent = 0

    for item in rendered:
        lead = item["lead"]
        email = item["email"]
        try:
            resend.Emails.send({
                "from": from_addr,
                "to": [lead["email"]],
                "subject": email["subject"],
                "text": email["body"],
            })
            sent += 1
        except Exception as exc:  # noqa: BLE001
            console.print(f"[red]Failed to send to {lead.get('email')}: {exc}[/red]")

    console.print(f"\n[green]Sent {sent}/{len(rendered)} emails via Resend.[/green]")
