"""Entry point — `mi` command group."""

import click
from mi.commands.sales import sales
from mi.commands.data import data
from mi.commands.report import report


@click.group()
@click.version_option(package_name="mi-cli")
def cli() -> None:
    """Maghreb Insights operator CLI."""


cli.add_command(sales)
cli.add_command(data)
cli.add_command(report)
