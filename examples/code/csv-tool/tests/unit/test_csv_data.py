"""Unit tests for csv_data."""

import pytest

from csvtool import CsvData


@pytest.mark.parametrize("count", [0, 1, 3])
def test_counts(count):
    """Rows and columns are counted separately."""
    data = CsvData(headers=["a", "b"], rows=[{"a": "1", "b": "2"}] * count)

    assert data.row_count == count
    assert data.column_count == 2


def test_missing_values_are_the_empty_ones():
    """A blank space or a zero is a value."""
    data = CsvData(["a", "b"], [{"a": "", "b": "0"}, {"a": " ", "b": ""}])

    assert data.missing_values == 2


def test_numeric_columns():
    """Only the columns in which every value is a number."""
    data = CsvData(
        headers=["age", "mixed", "name", "incomplete"],
        rows=[
            {"age": "10.5", "mixed": "10", "name": "Ana", "incomplete": "1"},
            {"age": "-20", "mixed": "x", "name": "Luis", "incomplete": ""},
        ],
    )

    assert data.numeric_columns() == {"age": [10.5, -20.0]}


def test_no_rows_no_numeric_columns():
    """Without values there is nothing to say about a column."""
    assert not CsvData(headers=["age"]).numeric_columns()
