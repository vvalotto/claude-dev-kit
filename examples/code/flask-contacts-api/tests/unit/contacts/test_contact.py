"""Unit tests for the Contact model."""

import pytest

from app.general.contacts import Contact, ContactValidationError


def _contact(**overrides) -> Contact:
    values = {'nombre': 'Ana', 'email': 'ana@example.com', 'telefono': '555-1234'}
    return Contact(**(values | overrides))


@pytest.mark.parametrize('field', ['nombre', 'email', 'telefono'])
@pytest.mark.parametrize('value', ['', '   ', None, 5])
def test_every_field_is_required(field, value):
    """Empty, blank, missing or non-text values are rejected."""
    with pytest.raises(ContactValidationError, match=f'{field} is required'):
        _contact(**{field: value})


@pytest.mark.parametrize(
    'email', ['test@example.com', 'user.name@domain.co.uk', 'test+tag@example.com']
)
def test_accepts_valid_emails(email):
    """Common email formats are valid."""
    assert _contact(email=email).email == email


@pytest.mark.parametrize(
    'email',
    ['invalid-email', '@example.com', 'test@', 'test@domain', 'a b@example.com', 'a@b.com\n'],
)
def test_rejects_invalid_emails(email):
    """An email needs text, an @ and a domain with a dot."""
    with pytest.raises(ContactValidationError, match='Invalid email format'):
        _contact(email=email)


def test_from_dict_ignores_unknown_fields_and_id():
    """The ID is never taken from external data."""
    data = {'nombre': 'Ana', 'email': 'ana@example.com', 'telefono': '1', 'id': 9, 'x': 0}

    assert Contact.from_dict(data) == _contact(telefono='1')


def test_to_dict():
    """The dictionary has the four fields."""
    assert _contact(id=7).to_dict() == {
        'id': 7,
        'nombre': 'Ana',
        'email': 'ana@example.com',
        'telefono': '555-1234',
    }
