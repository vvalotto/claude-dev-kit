"""Command line of CSV Tool: parses the arguments and uses the public API."""

import argparse
import csv
import sys
from collections.abc import Sequence

import csvtool


def create_parser() -> argparse.ArgumentParser:
    """Create and return the argument parser for csvtool.

    Returns:
        Configured ArgumentParser with all subcommands.
    """
    parser = argparse.ArgumentParser(
        prog="csvtool",
        description="CSV manipulation utility — convert, filter, merge and analyze CSV files.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  csvtool convert data.csv data.json\n"
            "  csvtool filter data.csv city Madrid\n"
            "  csvtool merge file1.csv file2.csv merged.csv\n"
            "  csvtool stats data.csv\n"
        ),
    )

    subparsers = parser.add_subparsers(dest="command", metavar="COMMAND")

    # convert
    convert_parser = subparsers.add_parser(
        "convert", help="Convert a CSV file to JSON format"
    )
    convert_parser.add_argument("input", help="Input CSV file path")
    convert_parser.add_argument("output", help="Output JSON file path")
    convert_parser.set_defaults(handler=_convert)

    # filter
    filter_parser = subparsers.add_parser(
        "filter", help="Filter CSV rows where COLUMN equals VALUE"
    )
    filter_parser.add_argument("input", help="Input CSV file path")
    filter_parser.add_argument("column", help="Column name to filter on")
    filter_parser.add_argument("value", help="Value to match (case-sensitive)")
    filter_parser.set_defaults(handler=_filter)

    # merge
    merge_parser = subparsers.add_parser(
        "merge", help="Merge two or more CSV files into one"
    )
    merge_parser.add_argument("files", nargs="+", help="Input CSV files (minimum 2)")
    merge_parser.add_argument("output", help="Output merged CSV file path")
    merge_parser.set_defaults(handler=_merge)

    # stats
    stats_parser = subparsers.add_parser(
        "stats", help="Show statistics for a CSV file"
    )
    stats_parser.add_argument("input", help="Input CSV file path")
    stats_parser.set_defaults(handler=_stats)

    return parser


def run(args: Sequence[str] | None = None) -> int:
    """Parse the arguments and execute the requested command.

    Args:
        args: Argument list (uses sys.argv if None).

    Returns:
        Exit code: 0 on success, 1 on error.
    """
    parser = create_parser()
    options = parser.parse_args(args)

    if options.command is None:
        parser.print_help()
        return 1

    try:
        options.handler(options)
    except csvtool.CsvToolError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


def _convert(options: argparse.Namespace) -> None:
    data = csvtool.read_csv(options.input)
    csvtool.write_json(data, options.output)
    print(f"Converted {data.row_count} rows from {options.input} to {options.output}")


def _filter(options: argparse.Namespace) -> None:
    data = csvtool.read_csv(options.input)
    result = csvtool.filter_rows(data, options.column, options.value)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerows(row.values() for row in result.rows)
    print(
        f"Filtered {result.row_count} rows where {options.column}={options.value}",
        file=sys.stderr,
    )


def _merge(options: argparse.Namespace) -> None:
    result = csvtool.merge([csvtool.read_csv(path) for path in options.files])
    csvtool.write_csv(result, options.output)
    print(f"Merged {result.row_count} rows from {len(options.files)} files into {options.output}")


def _stats(options: argparse.Namespace) -> None:
    stats = csvtool.calculate_stats(csvtool.read_csv(options.input))
    print(f"File: {options.input}")
    print(f"Rows: {stats.row_count}")
    print(f"Columns: {len(stats.headers)} ({', '.join(stats.headers)})")
    if stats.numeric:
        print("Numeric columns:")
    for name, column in stats.numeric.items():
        print(f"  {name}: avg={column.average}, min={column.minimum}, max={column.maximum}")
    print(f"Missing values: {stats.missing_values}")
