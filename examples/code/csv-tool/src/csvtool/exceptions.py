"""Errors that CSV Tool reports to whoever uses it."""


class CsvToolError(Exception):
    """Base of all the errors of the package."""


class FileAccessError(CsvToolError):
    """A file cannot be read or written."""


class InvalidCsvError(CsvToolError):
    """The content of a file is not a valid CSV."""


class ColumnNotFoundError(CsvToolError):
    """The requested column is not in the headers."""


class MergeError(CsvToolError):
    """The data cannot be merged."""
