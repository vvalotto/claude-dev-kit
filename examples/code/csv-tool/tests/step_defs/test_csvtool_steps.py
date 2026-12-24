"""Step definitions of US-057 (CSV Tool)."""

import csv
import io
import shlex
from pathlib import Path
from types import SimpleNamespace

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from csvtool import read_csv
from csvtool.cli import run

scenarios("US-057-csvtool.feature")


@pytest.fixture
def result():
    """What the last command returned and printed."""
    return SimpleNamespace(exit_code=None, stdout="", stderr="")


@given("a directory with the sample CSV files")
def sample_files(workdir):
    """Work in a directory with copies of the samples."""
    assert (workdir / "sample1.csv").is_file()


@when(parsers.parse('I run "{command_line}"'))
def run_command(command_line, result, capsys):
    """Execute the command and keep its output."""
    try:
        result.exit_code = run(shlex.split(command_line)[1:])
    except SystemExit as exit_:
        result.exit_code = exit_.code
    result.stdout, result.stderr = capsys.readouterr()


@then(parsers.parse("the command exits with code {code:d}"))
def check_exit_code(result, code):
    """The exit code says if the command worked."""
    assert result.exit_code == code, result.stderr


@then(parsers.parse('the file "{path}" exists'))
def check_file_exists(path):
    """The command created the file."""
    assert Path(path).is_file()


@then(parsers.parse('the output contains "{text}"'))
def check_output_contains(result, text):
    """The user reads the text."""
    assert text in result.stdout + result.stderr


@then(parsers.parse('the output contains only the rows where "{column}" equals "{value}"'))
def check_filtered_rows(result, column, value):
    """Neither more nor fewer rows than those of the file."""
    expected = [list(row.values()) for row in read_csv("sample1.csv").rows if row[column] == value]
    assert expected
    assert list(csv.reader(io.StringIO(result.stdout))) == expected
