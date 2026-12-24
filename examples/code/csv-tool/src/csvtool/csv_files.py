"""Reading and writing files: the only module that touches the disk."""

import csv
import json
from pathlib import Path

from csvtool.constants import CSV_EXTENSION, ENCODING
from csvtool.csv_data import CsvData
from csvtool.exceptions import FileAccessError, InvalidCsvError


def read_csv(path: str) -> CsvData:
    """Read a CSV file.

    A row with fewer values than headers is completed with empty values.

    Args:
        path: Path of the file, with .csv extension.

    Returns:
        The content of the file.

    Raises:
        FileAccessError: If the file does not exist or cannot be read.
        InvalidCsvError: If the file is not a CSV, or a row has too many values.
    """
    if not path.lower().endswith(CSV_EXTENSION):
        raise InvalidCsvError(f"File must have {CSV_EXTENSION} extension: {path}")
    if not Path(path).is_file():
        raise FileAccessError(f"File not found: {path}")

    try:
        with open(path, newline="", encoding=ENCODING) as csv_file:
            reader = csv.DictReader(csv_file, restval="")
            rows = list(reader)
            headers = list(reader.fieldnames or [])
    except OSError as error:
        raise FileAccessError(f"Cannot read {path}: {error.strerror}") from error
    except (UnicodeDecodeError, csv.Error) as error:
        raise InvalidCsvError(f"Not a valid CSV file: {path}") from error

    for number, row in enumerate(rows, start=1):
        if None in row:
            raise InvalidCsvError(f"Row {number} has more values than headers: {path}")
    return CsvData(headers=headers, rows=rows)


def write_csv(data: CsvData, path: str) -> None:
    """Write the data as a CSV file.

    Args:
        data: Data to write.
        path: Path of the file; it is overwritten if it exists.

    Raises:
        FileAccessError: If the file cannot be written.
    """
    try:
        with open(path, "w", newline="", encoding=ENCODING) as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=data.headers)
            writer.writeheader()
            writer.writerows(data.rows)
    except OSError as error:
        raise FileAccessError(f"Cannot write {path}: {error.strerror}") from error


def write_json(data: CsvData, path: str) -> None:
    """Write the rows as a JSON array of objects.

    Args:
        data: Data to write.
        path: Path of the file; it is overwritten if it exists.

    Raises:
        FileAccessError: If the file cannot be written.
    """
    try:
        with open(path, "w", encoding=ENCODING) as json_file:
            json.dump(data.rows, json_file, indent=2, ensure_ascii=False)
    except OSError as error:
        raise FileAccessError(f"Cannot write {path}: {error.strerror}") from error
