"""Unit tests for filtering."""

import pytest

from csvtool import ColumnNotFoundError, filter_rows


@pytest.mark.parametrize(
    ("value", "names"),
    [("Paris", ["Alice", "Bob"]), ("London", ["Carol"]), ("paris", []), ("Par", [])],
)
def test_filter_matches_the_whole_value(people, value, names):
    """The comparison is exact and case-sensitive."""
    result = filter_rows(people, "city", value)

    assert [row["name"] for row in result.rows] == names
    assert result.headers == people.headers


def test_filter_does_not_change_the_original(people):
    """The function is pure."""
    filter_rows(people, "city", "London")

    assert people.row_count == 3


def test_unknown_column(people):
    """The error says which columns exist."""
    with pytest.raises(ColumnNotFoundError, match="'x' not found.*name, age, city"):
        filter_rows(people, "x", "Paris")
