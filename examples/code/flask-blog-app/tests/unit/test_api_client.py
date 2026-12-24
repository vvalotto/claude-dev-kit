"""Unit tests for APIClient, with a double of requests."""
from unittest.mock import patch

import pytest
import requests

from webapp.api_client import APIClient, BackendError

URL = 'http://backend/api/posts'
POST = {'title': 'T', 'content': 'C', 'author': 'A'}


@pytest.fixture
def request_mock():
    """Double of requests.request."""
    with patch('webapp.api_client.requests.request', autospec=True) as mock:
        yield mock


@pytest.fixture
def client():
    """Client under test."""
    return APIClient('http://backend', timeout=3)


def _response(status: int, body: str = '{}') -> requests.Response:
    response = requests.Response()
    response.status_code = status
    response._content = body.encode()  # pylint: disable=protected-access
    return response


def test_every_request_has_a_timeout(client, request_mock):
    """The configured timeout reaches requests."""
    request_mock.return_value = _response(200, '{"data": [], "total": 0}')

    assert client.get_posts(page=2, per_page=10) == {'data': [], 'total': 0}
    request_mock.assert_called_once_with(
        'GET', URL, timeout=3, params={'page': 2, 'per_page': 10}
    )


def test_missing_post_is_an_answer(client, request_mock):
    """A 404 on a post is not an error of the backend."""
    request_mock.return_value = _response(404)

    assert client.get_post(9) is None
    assert client.update_post(9, POST) is False
    assert client.delete_post(9) is False


@pytest.mark.parametrize('status', [400, 404, 500])
def test_http_errors_become_backend_errors(client, request_mock, status):
    """A 404 on the collection means that the address is wrong."""
    request_mock.return_value = _response(status)

    with pytest.raises(BackendError):
        client.get_posts(page=1, per_page=10)


@pytest.mark.parametrize('error', [requests.ConnectionError, requests.Timeout])
def test_network_errors_become_backend_errors(client, request_mock, error):
    """Nobody outside the client has to know about requests."""
    request_mock.side_effect = error

    with pytest.raises(BackendError):
        client.create_post(POST)
