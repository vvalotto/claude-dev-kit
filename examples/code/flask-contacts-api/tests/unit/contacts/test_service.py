"""Unit tests for ContactService, with a double of its repository."""

from unittest.mock import create_autospec

import pytest

from app.general.contacts import (
    Contact,
    ContactNotFoundError,
    ContactRepository,
    ContactService,
    ContactValidationError,
)

ANA = Contact(id=1, nombre='Ana', email='ana@example.com', telefono='555-1234')
DATA = {'nombre': 'Ana', 'email': 'ana@example.com', 'telefono': '555-1234'}


@pytest.fixture
def repository():
    """Double of the repository, with Ana stored."""
    double = create_autospec(ContactRepository, instance=True)
    double.get_by_id.return_value = ANA
    double.update.side_effect = lambda contact: contact
    return double


@pytest.fixture
def service(repository):
    """Service under test."""
    return ContactService(repository)


def test_list_contacts(service, repository):
    """The contacts come from the repository."""
    repository.get_all.return_value = [ANA]

    assert service.list_contacts() == [ANA]


def test_create_contact(service, repository):
    """The new contact reaches the repository without an ID."""
    repository.create.return_value = ANA

    assert service.create_contact(DATA) == ANA
    repository.create.assert_called_once_with(Contact(**DATA))


def test_create_contact_with_invalid_data_stores_nothing(service, repository):
    """A contact with invalid data never reaches the repository."""
    with pytest.raises(ContactValidationError):
        service.create_contact({'nombre': 'Ana'})

    repository.create.assert_not_called()


def test_replace_contact_changes_every_field(service):
    """PUT keeps the ID and nothing else."""
    data = {'nombre': 'Eva', 'email': 'eva@example.com', 'telefono': '555-0000'}

    assert service.replace_contact(1, data) == Contact(id=1, **data)


def test_replace_contact_requires_every_field(service, repository):
    """PUT with a missing field is invalid."""
    with pytest.raises(ContactValidationError):
        service.replace_contact(1, {'telefono': '555-0000'})

    repository.update.assert_not_called()


def test_modify_contact_changes_only_the_fields_sent(service):
    """PATCH keeps what was not sent."""
    modified = service.modify_contact(1, {'telefono': '555-9999'})

    assert modified == Contact(
        id=1, nombre='Ana', email='ana@example.com', telefono='555-9999'
    )


def test_modify_contact_validates_the_result(service, repository):
    """PATCH cannot leave an invalid contact."""
    with pytest.raises(ContactValidationError):
        service.modify_contact(1, {'email': 'invalid'})

    repository.update.assert_not_called()


def test_delete_contact(service, repository):
    """Deleting an existing contact ends without errors."""
    repository.delete.return_value = True

    service.delete_contact(1)

    repository.delete.assert_called_once_with(1)


@pytest.mark.parametrize(
    'use_case',
    [
        lambda service: service.get_contact(999),
        lambda service: service.replace_contact(999, DATA),
        lambda service: service.modify_contact(999, DATA),
        lambda service: service.delete_contact(999),
    ],
    ids=['get', 'replace', 'modify', 'delete'],
)
def test_missing_contact_raises_not_found(service, repository, use_case):
    """Every use case that needs a contact fails with the domain exception."""
    repository.get_by_id.return_value = None
    repository.delete.return_value = False

    with pytest.raises(ContactNotFoundError, match='999 not found'):
        use_case(service)
