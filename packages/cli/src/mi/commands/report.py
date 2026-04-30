"""mi report — PDF generation and publishing commands."""

from __future__ import annotations

import click
from rich.console import Console

console = Console()


@click.group()
def report() -> None:
    """Report generation and publishing commands."""


@report.command("generate")
@click.argument("template")
@click.argument("country")
@click.argument("year", type=int)
@click.option("--output", "-o", default=None, help="Output PDF path")
@click.option("--sample", is_flag=True, default=False, help="Generate 8-page watermarked sample")
@click.option("--data-dir", default="data/processed", show_default=True)
def generate(
    template: str,
    country: str,
    year: int,
    output: str | None,
    sample: bool,
    data_dir: str,
) -> None:
    """Generate a report PDF.

    TEMPLATE: template name, e.g. consumer_spending_v1
    COUNTRY:  e.g. Tunisia
    YEAR:     survey year, e.g. 2022

    Example: mi report generate consumer_spending_v1 Tunisia 2022 --sample
    """
    from pathlib import Path

    out_path = output or f"{country.lower().replace(' ', '_')}_{template}_{year}{'_sample' if sample else ''}.pdf"

    console.print(
        f"Generating [bold]{template}[/bold] for [bold]{country} {year}[/bold]"
        + (" [yellow](SAMPLE)[/yellow]" if sample else "")
    )

    try:
        from report_generator.engine import render_pdf  # type: ignore[import]

        context = {
            "country": country,
            "year": year,
            "is_sample": sample,
            "data_dir": data_dir,
        }
        render_pdf(
            template_name=template,
            context=context,
            output_path=out_path,
            sample=sample,
        )
        console.print(f"[green]✓ PDF written: {out_path}[/green]")
    except ImportError:
        console.print("[red]report-generator package not available in this environment[/red]")
        raise SystemExit(1)
    except Exception as exc:  # noqa: BLE001
        console.print(f"[red]Generation failed: {exc}[/red]")
        raise SystemExit(1)


@report.command("publish")
@click.argument("pdf_path", type=click.Path(exists=True))
@click.option("--slug", required=True, help="Report slug for catalog registration")
@click.option("--dry-run", is_flag=True, default=False, help="Upload only, skip DB registration")
def publish(pdf_path: str, slug: str, dry_run: bool) -> None:
    """Upload a PDF to R2 and register in the catalog database.

    Returns a signed URL valid for 1 year.
    """
    import os
    from pathlib import Path

    r2_bucket = os.getenv("R2_BUCKET_NAME")
    r2_endpoint = os.getenv("R2_ENDPOINT_URL")
    aws_key = os.getenv("R2_ACCESS_KEY_ID") or os.getenv("AWS_ACCESS_KEY_ID")
    aws_secret = os.getenv("R2_SECRET_ACCESS_KEY") or os.getenv("AWS_SECRET_ACCESS_KEY")

    if not all([r2_bucket, r2_endpoint, aws_key, aws_secret]):
        console.print("[red]R2 credentials not configured. Set R2_BUCKET_NAME, R2_ENDPOINT_URL, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY in .env[/red]")
        raise SystemExit(1)

    import boto3

    s3 = boto3.client(
        "s3",
        endpoint_url=r2_endpoint,
        aws_access_key_id=aws_key,
        aws_secret_access_key=aws_secret,
        region_name="auto",
    )

    pdf = Path(pdf_path)
    key = f"reports/{slug}/{pdf.name}"

    console.print(f"Uploading [bold]{pdf.name}[/bold] → r2://{r2_bucket}/{key}")
    s3.upload_file(str(pdf), r2_bucket, key, ExtraArgs={"ContentType": "application/pdf"})

    signed_url = s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": r2_bucket, "Key": key},
        ExpiresIn=365 * 24 * 3600,
    )
    console.print(f"[green]✓ Uploaded. Signed URL (1 year):[/green]\n{signed_url}")

    if not dry_run:
        _register_in_db(slug, key, signed_url)


def _register_in_db(slug: str, r2_key: str, signed_url: str) -> None:
    import os
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        console.print("[yellow]DATABASE_URL not set — skipping DB registration[/yellow]")
        return
    console.print("[dim]DB registration not yet implemented — update via API admin endpoint[/dim]")
