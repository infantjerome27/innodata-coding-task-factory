"""Task 01: Group command aliases.

New feature (does not exist in Click 8.5.1): a Group can register short
aliases for a subcommand, either on the Group (``aliases={...}``) or per
command (``add_command(cmd, aliases=[...])``). Typing an alias invokes the
canonical command; help shows the alias next to the command.
"""
import click
from click.testing import CliRunner


def _make_cli():
    @click.group(aliases={"ls": "list", "rm": "remove"})
    def cli():
        """Demo group."""

    @cli.command()
    def list():
        """List items."""
        click.echo("listed")

    @cli.command()
    def remove():
        """Remove an item."""
        click.echo("removed")

    return cli


def test_alias_invokes_command():
    cli = _make_cli()
    result = CliRunner().invoke(cli, ["ls"])
    assert result.exit_code == 0, result.output
    assert "listed" in result.output


def test_alias_second_command():
    cli = _make_cli()
    result = CliRunner().invoke(cli, ["rm"])
    assert result.exit_code == 0, result.output
    assert "removed" in result.output


def test_canonical_name_still_works():
    cli = _make_cli()
    result = CliRunner().invoke(cli, ["list"])
    assert result.exit_code == 0, result.output
    assert "listed" in result.output


def test_alias_shown_in_help():
    cli = _make_cli()
    result = CliRunner().invoke(cli, ["--help"])
    assert result.exit_code == 0, result.output
    assert "ls" in result.output
    assert "alias" in result.output


def test_add_command_aliases():
    @click.group()
    def cli():
        pass

    @click.command()
    def status():
        click.echo("ok")

    cli.add_command(status, aliases=["st", "stat"])
    result = CliRunner().invoke(cli, ["st"])
    assert result.exit_code == 0, result.output
    assert "ok" in result.output


def test_alias_collision_rejected():
    @click.group()
    def cli():
        pass

    @click.command()
    def status():
        click.echo("ok")

    cli.add_command(status)
    try:
        cli.add_command(status, name="other", aliases=["status"])
    except ValueError:
        return
    raise AssertionError("alias colliding with a command name was accepted")


def test_unknown_command_still_errors():
    cli = _make_cli()
    result = CliRunner().invoke(cli, ["nope"])
    assert result.exit_code != 0
    assert "No such command" in result.output
