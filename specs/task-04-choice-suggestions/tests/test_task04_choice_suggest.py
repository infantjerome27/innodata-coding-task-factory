"""Task 04: "Did you mean ...?" suggestions for Choice.

New feature (does not exist in Click 8.5.1): ``Choice(..., suggest=True)``
appends a closest-match suggestion to the invalid-choice error message.
"""
import click
from click.testing import CliRunner


def _make_cli(suggest=True):
    @click.command()
    @click.option("--color", type=click.Choice(["red", "green", "blue"], suggest=suggest))
    def cli(color):
        click.echo(f"color={color}")

    return cli


def test_typo_suggests_closest_choice():
    result = CliRunner().invoke(_make_cli(), ["--color", "reed"])
    assert result.exit_code == 2, result.output
    assert "Did you mean 'red'?" in result.output


def test_typo_suggests_green():
    result = CliRunner().invoke(_make_cli(), ["--color", "gren"])
    assert result.exit_code == 2, result.output
    assert "Did you mean 'green'?" in result.output


def test_valid_choice_unaffected():
    result = CliRunner().invoke(_make_cli(), ["--color", "blue"])
    assert result.exit_code == 0, result.output
    assert "color=blue" in result.output


def test_suggest_off_keeps_old_message():
    result = CliRunner().invoke(_make_cli(suggest=False), ["--color", "reed"])
    assert result.exit_code == 2, result.output
    assert "Did you mean" not in result.output
    assert "reed" in result.output


def test_no_close_match_no_suggestion():
    result = CliRunner().invoke(_make_cli(), ["--color", "zzzz"])
    assert result.exit_code == 2, result.output
    assert "Did you mean" not in result.output
