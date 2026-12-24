"""Pytest configuration and fixtures."""

import pytest

from app import create_app


@pytest.fixture(params=['memoria', 'json'])
def app(request, tmp_path):
    """Application with an empty storage, once per repository implementation."""
    return create_app({
        'TESTING': True,
        'CONTACTS_STORAGE': request.param,
        'CONTACTS_FILE': tmp_path / 'contacts.json',
    })


@pytest.fixture
def client(app):
    """HTTP client of the application."""
    return app.test_client()


@pytest.fixture
def sample_contact_dict():
    """Data of a valid contact."""
    return {
        'nombre': 'Juan Pérez',
        'email': 'juan.perez@email.com',
        'telefono': '555-1234',
    }
