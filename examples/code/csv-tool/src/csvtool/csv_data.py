"""Data model for the content of a CSV file."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class CsvData:
    """Content of a CSV file.

    Attributes:
        headers: Column names, in order.
        rows: One dict per row, from column name to value.

    Examples:
        >>> data = CsvData(headers=["name", "age"], rows=[{"name": "Ana", "age": "30"}])
        >>> data.row_count, data.column_count
        (1, 2)
    """

    headers: list[str]
    rows: list[dict[str, str]] = field(default_factory=list)

    @property
    def row_count(self) -> int:
        """Number of data rows."""
        return len(self.rows)

    @property
    def column_count(self) -> int:
        """Number of columns."""
        return len(self.headers)

    @property
    def missing_values(self) -> int:
        """Number of empty values."""
        return sum(value == "" for row in self.rows for value in row.values())

    def numeric_columns(self) -> dict[str, list[float]]:
        """Return the columns in which every value is a number.

        Returns:
            Dict from column name to its values.

        Examples:
            >>> CsvData(["a", "b"], [{"a": "1", "b": "x"}]).numeric_columns()
            {'a': [1.0]}
        """
        columns = {}
        for header in self.headers:
            values = _to_numbers([row[header] for row in self.rows])
            if values:
                columns[header] = values
        return columns


def _to_numbers(values: list[str]) -> list[float]:
    """Convert the values, or return an empty list if any is not a number."""
    try:
        return [float(value) for value in values]
    except ValueError:
        return []
