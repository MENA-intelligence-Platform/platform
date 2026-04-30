"""Tests for data and report CLI commands (error paths and help)."""

from click.testing import CliRunner
from mi.cli import cli


def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "sales" in result.output
    assert "data" in result.output
    assert "report" in result.output


def test_data_list_missing_registry():
    runner = CliRunner()
    with runner.isolated_filesystem():
        result = runner.invoke(cli, ["data", "list"])
        assert result.exit_code != 0


def test_data_ingest_missing_path():
    runner = CliRunner()
    with runner.isolated_filesystem():
        result = runner.invoke(cli, ["data", "ingest", "Tunisia", "HBS"])
        assert result.exit_code != 0


def test_report_generate_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["report", "generate", "--help"])
    assert result.exit_code == 0
    assert "TEMPLATE" in result.output


def test_report_publish_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["report", "publish", "--help"])
    assert result.exit_code == 0


def test_sales_send_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["sales", "send", "--help"])
    assert result.exit_code == 0
    assert "--csv" in result.output
    assert "--sequence" in result.output
    assert "--dry-run" in result.output


def test_sales_sample_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["sales", "sample", "--help"])
    assert result.exit_code == 0
    assert "--to" in result.output
    assert "--report" in result.output


def test_version():
    runner = CliRunner()
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output
