"""Statistics of a CSV content."""

import statistics
from dataclasses import dataclass

from csvtool.constants import STATS_DECIMALS
from csvtool.csv_data import CsvData


@dataclass(frozen=True)
class ColumnStats:
    """Average and range of a numeric column."""

    average: float
    minimum: float
    maximum: float


@dataclass(frozen=True)
class CsvStats:
    """Summary of a CSV content.

    Attributes:
        row_count: Number of data rows.
        headers: Column names.
        numeric: Statistics of each numeric column, by name.
        missing_values: Number of empty values.
    """

    row_count: int
    headers: list[str]
    numeric: dict[str, ColumnStats]
    missing_values: int


def calculate_stats(data: CsvData) -> CsvStats:
    """Summarize the data.

    Args:
        data: Data to describe.

    Returns:
        Its size, its missing values and the statistics of its numeric columns.

    Examples:
        >>> calculate_stats(CsvData(["a"], [{"a": "1"}, {"a": "2"}])).numeric["a"]
        ColumnStats(average=1.5, minimum=1.0, maximum=2.0)
    """
    numeric = {
        name: ColumnStats(
            average=round(statistics.fmean(values), STATS_DECIMALS),
            minimum=min(values),
            maximum=max(values),
        )
        for name, values in data.numeric_columns().items()
    }
    return CsvStats(
        row_count=data.row_count,
        headers=data.headers,
        numeric=numeric,
        missing_values=data.missing_values,
    )
