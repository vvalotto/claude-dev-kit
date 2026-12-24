"""Integration tests: the command line on real files."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

import csvtool
from csvtool.cli import run

SOURCE = Path(csvtool.__file__).parents[1]


def test_convert(workdir, capsys):
    """The JSON file has every row."""
    assert run(["convert", "sample1.csv", "out.json"]) == 0

    rows = json.loads((workdir / "out.json").read_text(encoding="utf-8"))
    assert [row["name"] for row in rows][:2] == ["Juan Pérez", "María García"]
    assert capsys.readouterr().out == "Converted 5 rows from sample1.csv to out.json\n"


def test_filter_prints_csv(workdir, capsys):
    """The rows go to the output and the summary to the error stream."""
    (workdir / "data.csv").write_text('name,city\n"Ruiz, Ana",Lima\nLuis,Quito\n', encoding="utf-8")

    assert run(["filter", "data.csv", "city", "Lima"]) == 0

    captured = capsys.readouterr()
    assert captured.out == '"Ruiz, Ana",Lima\n'
    assert captured.err == "Filtered 1 rows where city=Lima\n"


def test_merge_three_files(workdir, capsys):
    """The last argument is the output."""
    assert run(["merge", "sample1.csv", "sample2.csv", "sample1.csv", "out.csv"]) == 0

    assert csvtool.read_csv("out.csv").row_count == 13
    assert "Merged 13 rows from 3 files into out.csv" in capsys.readouterr().out


def test_stats(workdir, capsys):
    """The whole report."""
    assert run(["stats", "sample1.csv"]) == 0

    assert capsys.readouterr().out.splitlines() == [
        "File: sample1.csv",
        "Rows: 5",
        "Columns: 5 (name, age, city, score, active)",
        "Numeric columns:",
        "  age: avg=32.0, min=22.0, max=45.0",
        "  score: avg=82.34, min=67.2, max=92.0",
        "Missing values: 0",
    ]


def test_stats_without_numeric_columns(workdir, capsys):
    """The section is left out."""
    (workdir / "data.csv").write_text("name\nAna\n", encoding="utf-8")

    assert run(["stats", "data.csv"]) == 0
    assert "Numeric" not in capsys.readouterr().out


@pytest.mark.parametrize(
    ("args", "message"),
    [
        (["convert", "missing.csv", "out.json"], "File not found: missing.csv"),
        (["convert", "sample1.csv", "missing/out.json"], "Cannot write missing/out.json"),
        (["filter", "sample1.csv", "country", "x"], "Column 'country' not found"),
        (["merge", "sample1.csv", "out.csv"], "At least 2 files"),
        (["stats", "data.txt"], "must have .csv extension"),
    ],
)
def test_errors_end_with_code_1(workdir, capsys, args, message):
    """The user reads a message, not a traceback."""
    assert run(args) == 1

    captured = capsys.readouterr()
    assert captured.err.startswith("Error: ")
    assert message in captured.err
    assert captured.out == ""


def test_python_m_csvtool(workdir):
    """The package can be executed, and returns the exit code."""
    result = subprocess.run(
        [sys.executable, "-m", "csvtool", "stats", "missing.csv"],
        env={"PYTHONPATH": str(SOURCE)},
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 1
    assert result.stderr == "Error: File not found: missing.csv\n"
