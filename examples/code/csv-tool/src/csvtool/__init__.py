"""CSV Tool: convert, filter, merge and describe CSV files.

What is listed in ``__all__`` is the public API; the rest is internal.
"""

from csvtool.csv_data import CsvData
from csvtool.csv_files import read_csv, write_csv, write_json
from csvtool.exceptions import (
    ColumnNotFoundError,
    CsvToolError,
    FileAccessError,
    InvalidCsvError,
    MergeError,
)
from csvtool.filtering import filter_rows
from csvtool.merging import merge
from csvtool.stats import ColumnStats, CsvStats, calculate_stats

__version__ = "2.0.0"

__all__ = [
    "ColumnNotFoundError",
    "ColumnStats",
    "CsvData",
    "CsvStats",
    "CsvToolError",
    "FileAccessError",
    "InvalidCsvError",
    "MergeError",
    "calculate_stats",
    "filter_rows",
    "merge",
    "read_csv",
    "write_csv",
    "write_json",
]
