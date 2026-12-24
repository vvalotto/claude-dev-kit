"""Unit tests for merging."""

import pytest

from csvtool import CsvData, MergeError, merge


def _numbers(*values):
    return CsvData(["n"], [{"n": value} for value in values])


def test_merge_keeps_the_order():
    """First the rows of the first part, and so on."""
    result = merge([_numbers("3", "1"), _numbers(), _numbers("2")])

    assert result == _numbers("3", "1", "2")


@pytest.mark.parametrize("parts", [[], [_numbers("1")]])
def test_merge_needs_two_parts(parts):
    """One file is not a merge."""
    with pytest.raises(MergeError, match="At least 2 files"):
        merge(parts)


@pytest.mark.parametrize("headers", [["m"], ["n", "m"], []])
def test_merge_needs_the_same_headers(headers):
    """The error says which file is different."""
    with pytest.raises(MergeError, match="File 3 has different headers. Expected: n. Got:"):
        merge([_numbers("1"), _numbers("2"), CsvData(headers)])
