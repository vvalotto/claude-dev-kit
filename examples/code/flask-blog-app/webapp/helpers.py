"""Pure functions that adapt the data of the API to the view."""
from datetime import datetime


def format_datetime(value: str) -> str:
    """
    Format an ISO 8601 date and time for the reader.

    Examples:
        >>> format_datetime('2026-02-16T14:39:00+00:00')
        '16/02/2026 14:39'
    """
    return datetime.fromisoformat(value).strftime('%d/%m/%Y %H:%M')


def excerpt(text: str, length: int) -> str:
    """
    Return the beginning of a text, with an ellipsis if it was cut.

    Examples:
        >>> excerpt('Flask is easy', 5)
        'Flask...'
    """
    return text if len(text) <= length else f'{text[:length]}...'


def count_pages(total: int, per_page: int) -> int:
    """
    Return how many pages are needed to show every item.

    Examples:
        >>> count_pages(15, 10)
        2
    """
    return (total + per_page - 1) // per_page
