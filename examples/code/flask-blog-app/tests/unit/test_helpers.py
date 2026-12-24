"""Unit tests for the view helpers."""
import pytest

from webapp.helpers import count_pages, excerpt, format_datetime


def test_format_datetime():
    """The date is shown as day/month/year."""
    assert format_datetime('2026-02-16T14:39:00+00:00') == '16/02/2026 14:39'


@pytest.mark.parametrize(
    ('text', 'expected'), [('', ''), ('12345', '12345'), ('123456', '12345...')]
)
def test_excerpt_cuts_only_longer_texts(text, expected):
    """A text of exactly the limit is not cut."""
    assert excerpt(text, 5) == expected


@pytest.mark.parametrize(
    ('total', 'pages'), [(0, 0), (1, 1), (10, 1), (11, 2), (20, 2), (21, 3)]
)
def test_count_pages(total, pages):
    """The last page may be incomplete."""
    assert count_pages(total, 10) == pages
