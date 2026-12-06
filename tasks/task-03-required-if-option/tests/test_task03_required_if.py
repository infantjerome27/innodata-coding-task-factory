"""Task 03: conditionally required options (``required_if``).

New feature (does not exist in Click 8.5.1): an option can declare
``required_if="other"`` so it is required only when the named option was
given a truthy value, and optional otherwise.
"""
import click
from click.testing import CliRunner


def _make_cli():
    @click.command()
    @click.option("--auth", is_flag=True, help="Use token auth.")
    @click.option("--token", required_if="auth", help="Auth token.")
    @click.option("--mode", default="basic", help="Mode.")
    def cli(auth, token, mode):
        click.echo(f"auth={auth} token={token} mode={mode}")

    return cli


def test_missing_when_trigger_absent_ok():
    result = CliRunner().invoke(_make_cli(), [])
    assert result.exit_code == 0, result.output
    assert "token=None" in result.output


def test_missing_when_trigger_present_errors():
    result = CliRunner().invoke(_make_cli(), ["--auth"])
    assert result.exit_code == 2, result.output
    assert "required" in result.output.lower()
    assert "token" in result.output.lower()


def test_present_when_trigger_present_ok():
    result = CliRunner().invoke(_make_cli(), ["--auth", "--token", "secret"])
    assert result.exit_code == 0, result.output
    assert "token=secret" in result.output


def test_trigger_given_as_flag_after_dependent():
    # Order on the command line must not matter.
    result = CliRunner().invoke(_make_cli(), ["--token", "secret", "--auth"])
    assert result.exit_code == 0, result.output
    assert "token=secret" in result.output


def test_required_if_with_value_trigger():
    @click.command()
    @click.option("--mode", default="basic")
    @click.option("--api-key", required_if="mode")
    def cli(mode, api_key):
        click.echo(f"mode={mode} key={api_key}")

    # --mode has a truthy default, so --api-key is required.
    result = CliRunner().invoke(cli, [])
    assert result.exit_code == 2, result.output

    result = CliRunner().invoke(cli, ["--mode", "", "--api-key", "k"])
    assert result.exit_code == 0, result.output
