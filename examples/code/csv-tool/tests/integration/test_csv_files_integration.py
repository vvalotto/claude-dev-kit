"""Integration tests for csv_files, on real files."""

import json
import re

import pytest

from csvtool import (
    CsvData,
    FileAccessError,
    InvalidCsvError,
    read_csv,
    write_csv,
    write_json,
)

DATA = CsvData(["name", "note"], [{"name": "Ñandú, Ana", "note": 'dijo "hola"\ny se fue'}])


@pytest.fixture
def csv_path(tmp_path):
    """Path of a CSV file that does not exist yet."""
    return tmp_path / "data.csv"


def test_read_the_sample(workdir):
    """The sample file is read complete."""
    data = read_csv("sample1.csv")

    assert data.headers == ["name", "age", "city", "score", "active"]
    assert data.row_count == 5
    assert data.rows[0]["name"] == "Juan Pérez"


def test_written_csv_is_read_back(csv_path):
    """Commas, quotes, line breaks and accents survive."""
    write_csv(DATA, str(csv_path))

    assert read_csv(str(csv_path)) == DATA


def test_write_json(tmp_path):
    """One object per row, with readable accents."""
    path = tmp_path / "data.json"

    write_json(DATA, str(path))

    text = path.read_text(encoding="utf-8")
    assert json.loads(text) == DATA.rows
    assert "Ñandú" in text


def test_extension_in_upper_case(tmp_path):
    """DATA.CSV is a CSV too."""
    path = tmp_path / "DATA.CSV"
    path.write_text("a\n1\n", encoding="utf-8")

    assert read_csv(str(path)).row_count == 1


def test_short_row_is_completed(csv_path):
    """The values that are not there are empty."""
    csv_path.write_text("a,b\n1\n", encoding="utf-8")

    assert read_csv(str(csv_path)).rows == [{"a": "1", "b": ""}]


def test_long_row_is_rejected(csv_path):
    """A value without a header has no meaning."""
    csv_path.write_text("a,b\n1,2\n1,2,3\n", encoding="utf-8")

    with pytest.raises(InvalidCsvError, match="Row 2 has more values than headers"):
        read_csv(str(csv_path))


def test_binary_file_is_rejected(csv_path):
    """Having the extension is not enough."""
    csv_path.write_bytes(b"\xff\xfe\x00\x81")

    with pytest.raises(InvalidCsvError, match="Not a valid CSV file"):
        read_csv(str(csv_path))


@pytest.mark.parametrize("name", ["data.txt", "data", "data.csv.json"])
def test_other_extensions_are_rejected(name):
    """The extension is checked before looking for the file."""
    with pytest.raises(InvalidCsvError, match="must have .csv extension"):
        read_csv(name)


def test_missing_file(csv_path):
    """The error names the file."""
    with pytest.raises(FileAccessError, match=re.escape(f"File not found: {csv_path}")):
        read_csv(str(csv_path))


def test_directory_is_not_a_file(csv_path):
    """A directory can be called data.csv."""
    csv_path.mkdir()

    with pytest.raises(FileAccessError, match="File not found"):
        read_csv(str(csv_path))


def test_file_that_cannot_be_read(csv_path, mocker):
    """The operating system refuses the access."""
    csv_path.write_text("a\n", encoding="utf-8")
    mocker.patch("builtins.open", side_effect=PermissionError(13, "Permission denied"))

    with pytest.raises(FileAccessError, match="Cannot read .*: Permission denied"):
        read_csv(str(csv_path))


@pytest.mark.parametrize("write", [write_csv, write_json])
def test_output_directory_must_exist(tmp_path, write):
    """No directories are created."""
    with pytest.raises(FileAccessError, match="Cannot write .*: No such file or directory"):
        write(DATA, str(tmp_path / "missing" / "out"))
