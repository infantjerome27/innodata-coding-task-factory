"""Task 02: capped ``count`` options.

New feature (does not exist in Click 8.5.1): ``count=True`` options accept
``max_count=N``. Repeating the flag more than N times is a usage error.
"""
import click
from click.testing import CliRunner


def _make_cli(max_count=3):
    @click.command()
    @click.option("-v", "--verbose", count=True, max_count=max_count)
    def cli(verbose):
        click.echo(f"verbosity={verbose}")

    return cli


def test_count_within_max_ok():
    result = CliRunner().invoke(_make_cli(), ["-vvv"])
    assert result.exit_code == 0, result.output
    assert "verbosity=3" in result.output


def test_count_below_max_ok():
    result = CliRunner().invoke(_make_cli(), ["-v"])
    assert result.exit_code == 0, result.output
    assert "verbosity=1" in result.output


def test_count_above_max_is_usage_error():
    result = CliRunner().invoke(_make_cli(), ["-vvvv"])
    assert result.exit_code == 2, result.output
    assert "at most 3 times" in result.output


def test_count_above_max_long_form():
    result = CliRunner().invoke(_make_cli(), ["--verbose", "--verbose", "--verbose", "--verbose"])
    assert result.exit_code == 2, result.output
    assert "at most 3 times" in result.output


def test_max_zero_rejects_any_use():
    result = CliRunner().invoke(_make_cli(max_count=0), ["-v"])
    assert result.exit_code == 2, result.output


def test_max_count_without_count_rejected():
    try:
        click.option("--x", max_count=2)(lambda x: None)
    except TypeError:
        return
    raise AssertionError("max_count without count=True was accepted")
