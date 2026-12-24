"""Fixtures shared by the tests."""

import shutil
from pathlib import Path

import pytest

from csvtool import CsvData

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def people():
    """Three people of two cities."""
    return CsvData(
        headers=["name", "age", "city"],
        rows=[
            {"name": "Alice", "age": "30", "city": "Paris"},
            {"name": "Bob", "age": "25", "city": "Paris"},
            {"name": "Carol", "age": "40", "city": "London"},
        ],
    )


@pytest.fixture
def workdir(tmp_path, monkeypatch):
    """Current directory with a copy of the sample files."""
    for sample in FIXTURES.glob("*.csv"):
        shutil.copy(sample, tmp_path)
    monkeypatch.chdir(tmp_path)
    return tmp_path
