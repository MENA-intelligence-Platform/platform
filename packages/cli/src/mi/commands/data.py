"""mi data — dataset ingestion commands."""

from __future__ import annotations

import click
from rich.console import Console

console = Console()


@click.group()
def data() -> None:
    """Dataset ingestion and processing commands."""


@data.command("ingest")
@click.argument("country")
@click.argument("dataset")
@click.option("--raw-dir", default="data/raw", show_default=True, help="Directory containing raw data files")
@click.option("--processed-dir", default="data/processed", show_default=True, help="Output directory for parquet files")
@click.option("--no-db", is_flag=True, default=False, help="Skip Postgres upsert (write parquet only)")
def ingest(
    country: str,
    dataset: str,
    raw_dir: str,
    processed_dir: str,
    no_db: bool,
) -> None:
    """Ingest a dataset for a given country.

    Reads from RAW_DIR/<country>/<dataset>/, runs the registered adapter,
    writes parquet to PROCESSED_DIR/, and upserts to Postgres.

    Example: mi data ingest Tunisia HBS
    """
    from pathlib import Path
    import pandas as pd

    raw_path = Path(raw_dir) / country / dataset
    if not raw_path.exists():
        console.print(f"[red]Raw data path not found: {raw_path}[/red]")
        raise SystemExit(1)

    console.print(f"Ingesting [bold]{country}[/bold] / [bold]{dataset}[/bold] from {raw_path}")

    adapter = _get_adapter(dataset)
    if not adapter:
        console.print(f"[red]No adapter registered for dataset type '{dataset}'[/red]")
        raise SystemExit(1)

    df: pd.DataFrame = adapter.ingest(raw_path)
    console.print(f"[green]✓ Ingested {len(df):,} rows[/green]")

    out_dir = Path(processed_dir) / country
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{dataset.lower()}.parquet"
    df.to_parquet(out_path, index=False)
    console.print(f"[green]✓ Wrote parquet: {out_path}[/green]")

    if not no_db:
        _upsert_to_db(df, country, dataset)


@data.command("list")
def list_datasets() -> None:
    """List datasets in the registry."""
    import yaml
    from pathlib import Path
    from rich.table import Table

    registry_path = Path("data/registry.yaml")
    if not registry_path.exists():
        console.print("[red]data/registry.yaml not found[/red]")
        raise SystemExit(1)

    registry = yaml.safe_load(registry_path.read_text())
    table = Table(title="Data Registry", show_header=True)
    table.add_column("Country")
    table.add_column("Dataset ID")
    table.add_column("Type")
    table.add_column("Access")
    table.add_column("Format")

    for entry in registry.get("datasets", []):
        table.add_row(
            entry.get("country", ""),
            entry.get("dataset_id", ""),
            entry.get("type", ""),
            entry.get("access", ""),
            entry.get("format", ""),
        )
    console.print(table)


def _get_adapter(dataset: str):  # type: ignore[return]
    """Return the correct adapter for a dataset type string."""
    dataset_lower = dataset.lower()
    try:
        if "hbs" in dataset_lower or "household" in dataset_lower:
            from data_pipeline.adapters.hbs import HBSAdapter  # type: ignore[import]
            return HBSAdapter()
        if "lfs" in dataset_lower or "labour" in dataset_lower or "labor" in dataset_lower:
            from data_pipeline.adapters.lfs import LFSAdapter  # type: ignore[import]
            return LFSAdapter()
        if "findex" in dataset_lower or "financial" in dataset_lower:
            from data_pipeline.adapters.findex import FindexAdapter  # type: ignore[import]
            return FindexAdapter()
    except ImportError:
        console.print("[yellow]data-pipeline package not available in this environment[/yellow]")
    return None


def _upsert_to_db(df, country: str, dataset: str) -> None:  # type: ignore[type-arg]
    import os
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        console.print("[yellow]DATABASE_URL not set — skipping DB upsert[/yellow]")
        return
    console.print("[dim]DB upsert not yet implemented — use the API worker[/dim]")
