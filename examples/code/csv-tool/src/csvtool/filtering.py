"""Filtering of rows by the value of a column."""

from csvtool.csv_data import CsvData
from csvtool.exceptions import ColumnNotFoundError


def filter_rows(data: CsvData, column: str, value: str) -> CsvData:
    """Keep the rows where the column equals the value.

    Args:
        data: Data to filter; it is not modified.
        column: Column name.
        value: Value to match (case-sensitive).

    Returns:
        New data with the same headers and only the matching rows.

    Raises:
        ColumnNotFoundError: If the column is not in the headers.

    Examples:
        >>> data = CsvData(["city"], [{"city": "Madrid"}, {"city": "Lima"}])
        >>> filter_rows(data, "city", "Lima").rows
        [{'city': 'Lima'}]
    """
    if column not in data.headers:
        raise ColumnNotFoundError(
            f"Column '{column}' not found. Available columns: {', '.join(data.headers)}"
        )
    return CsvData(
        headers=data.headers, rows=[row for row in data.rows if row[column] == value]
    )
