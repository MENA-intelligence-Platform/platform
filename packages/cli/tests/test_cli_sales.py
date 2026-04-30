"""Tests for `mi sales` CLI commands."""

import csv
import tempfile
from pathlib import Path

import pytest
from click.testing import CliRunner

from mi.cli import cli


@pytest.fixture()
def leads_csv(tmp_path: Path) -> Path:
    path = tmp_path / "leads.csv"
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["company", "firstName", "lastName", "email", "title",
                        "country", "sector", "tier", "source", "reportSlug", "sectorKeyword"],
        )
        writer.writeheader()
        writer.writerow({
            "company": "Test Corp",
            "firstName": "Alice",
            "lastName": "Smith",
            "email": "alice@testcorp.com",
            "title": "Strategy Director",
            "country": "Tunisia",
            "sector": "Management Consulting",
            "tier": "A",
            "source": "linkedin",
            "reportSlug": "tunisia-consumer-spending-2022",
            "sectorKeyword": "client deliverables",
        })
    return path


def test_sales_send_dry_run(leads_csv: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(
        cli,
        ["sales", "send", "--csv", str(leads_csv), "--sequence", "default", "--step", "1", "--dry-run"],
    )
    assert result.exit_code == 0, result.output
    assert "Alice" in result.output or "Test Corp" in result.output or "default" in result.output.lower()


def test_sales_send_step_2(leads_csv: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(
        cli,
        ["sales", "send", "--csv", str(leads_csv), "--sequence", "default", "--step", "2", "--dry-run"],
    )
    assert result.exit_code == 0, result.output


def test_sales_send_unknown_sequence(leads_csv: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(
        cli,
        ["sales", "send", "--csv", str(leads_csv), "--sequence", "nonexistent_xyz"],
    )
    assert result.exit_code != 0


def test_sales_sample_dry_run() -> None:
    runner = CliRunner()
    result = runner.invoke(
        cli,
        ["sales", "sample",
         "--to", "prospect@example.com",
         "--name", "Bob",
         "--report", "tunisia-consumer-spending-2022",
         "--dry-run"],
    )
    assert result.exit_code == 0, result.output
    assert "DRY RUN" in result.output


def test_sales_sample_unknown_report() -> None:
    runner = CliRunner()
    result = runner.invoke(
        cli,
        ["sales", "sample",
         "--to", "x@example.com",
         "--report", "nonexistent-report-xyz",
         "--dry-run"],
    )
    assert result.exit_code == 0  # exits gracefully with error message
    assert "Unknown" in result.output or "nonexistent" in result.output
