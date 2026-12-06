"""Task 05: confirmation-attempt limit for ``prompt()``.

New feature (does not exist in Click 8.5.1): ``prompt(...,
confirmation_prompt=True, confirmation_attempts=N)`` aborts after N
mismatched confirmations instead of asking forever. ``confirmation_attempts=0``
(the default) keeps the historical unlimited behaviour.
"""
import click
from click.testing import CliRunner


def test_mismatch_then_match_succeeds():
    @click.command()
    def cli():
        value = click.prompt(
            "Password",
            hide_input=True,
            confirmation_prompt=True,
            confirmation_attempts=3,
        )
        click.echo(f"got {value}")

    # First pair mismatches, second pair matches.
    result = CliRunner().invoke(
        cli, input="secret\nwrong\nsecret\nsecret\n"
    )
    assert result.exit_code == 0, result.output
    assert "got secret" in result.output


def test_aborts_after_max_mismatches():
    @click.command()
    def cli():
        value = click.prompt(
            "Password",
            hide_input=True,
            confirmation_prompt=True,
            confirmation_attempts=2,
        )
        click.echo(f"got {value}")

    result = CliRunner().invoke(cli, input="a\nb\nc\nd\n")
    assert result.exit_code != 0, result.output
    assert "Too many mismatched confirmations" in result.output
    assert "got " not in result.output


def test_unlimited_by_default():
    @click.command()
    def cli():
        value = click.prompt(
            "Password",
            hide_input=True,
            confirmation_prompt=True,
        )
        click.echo(f"got {value}")

    # Three mismatches, then a match: still succeeds with no limit.
    result = CliRunner().invoke(
        cli, input="a\nb\nc\nd\ne\nf\nok\nok\n"
    )
    assert result.exit_code == 0, result.output
    assert "got ok" in result.output


def test_option_confirmation_attempts_wired_through():
    @click.command()
    @click.option(
        "--secret",
        prompt=True,
        hide_input=True,
        confirmation_prompt=True,
        confirmation_attempts=1,
    )
    def cli(secret):
        click.echo(f"got {secret}")

    result = CliRunner().invoke(cli, input="a\nb\n")
    assert result.exit_code != 0, result.output
    assert "Too many mismatched confirmations" in result.output
