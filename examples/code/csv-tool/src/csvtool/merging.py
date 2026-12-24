"""Merging of several CSV contents into one."""

from collections.abc import Sequence

from csvtool.csv_data import CsvData
from csvtool.exceptions import MergeError


def merge(parts: Sequence[CsvData]) -> CsvData:
    """Join the rows of all the parts, in order.

    Args:
        parts: Two or more contents with the same headers in the same order.

    Returns:
        New data with the rows of all the parts.

    Raises:
        MergeError: If there are fewer than two parts, or their headers differ.

    Examples:
        >>> merge([CsvData(["a"], [{"a": "1"}]), CsvData(["a"], [{"a": "2"}])]).rows
        [{'a': '1'}, {'a': '2'}]
    """
    if len(parts) < 2:
        raise MergeError("At least 2 files are required for merge")

    headers = parts[0].headers
    for number, part in enumerate(parts, start=1):
        if part.headers != headers:
            raise MergeError(
                f"File {number} has different headers. "
                f"Expected: {', '.join(headers)}. Got: {', '.join(part.headers)}"
            )
    return CsvData(headers=headers, rows=[row for part in parts for row in part.rows])
