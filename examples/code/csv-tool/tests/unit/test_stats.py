"""Unit tests for stats."""

from csvtool import ColumnStats, CsvData, CsvStats, calculate_stats


def test_calculate_stats():
    """Text columns are counted but have no average."""
    data = CsvData(
        ["name", "age"],
        [{"name": "Ana", "age": "20"}, {"name": "", "age": "25"}, {"name": "Luis", "age": "25"}],
    )

    assert calculate_stats(data) == CsvStats(
        row_count=3,
        headers=["name", "age"],
        numeric={"age": ColumnStats(average=23.33, minimum=20.0, maximum=25.0)},
        missing_values=1,
    )


def test_stats_of_an_empty_file():
    """There is nothing to average."""
    assert calculate_stats(CsvData(["a"])) == CsvStats(0, ["a"], {}, 0)
