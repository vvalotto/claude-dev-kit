"""Fixtures shared by the tests of the web application."""
from threading import Thread
from unittest.mock import patch

import pytest
from werkzeug.serving import make_server

from backend.blog_api import create_backend
from webapp import create_app
from webapp.api_client import APIClient
from webapp.config import TestingConfig


@pytest.fixture
def app():
    """Web application for tests."""
    return create_app(TestingConfig)


@pytest.fixture
def client(app):
    """HTTP client of the web application."""
    return app.test_client()


@pytest.fixture
def api():
    """Double of the APIClient that the routes use."""
    with patch('webapp.routes.APIClient', autospec=True) as api_class:
        yield api_class.return_value


@pytest.fixture
def backend_url():
    """Address of a demo backend, running and empty."""
    server = make_server('127.0.0.1', 0, create_backend())
    thread = Thread(target=server.serve_forever, args=(0.01,))
    thread.start()
    yield f'http://127.0.0.1:{server.server_port}'
    server.shutdown()
    thread.join()
    server.server_close()


@pytest.fixture
def api_client(backend_url):
    """Real client, connected to the demo backend."""
    return APIClient(backend_url, timeout=2)
