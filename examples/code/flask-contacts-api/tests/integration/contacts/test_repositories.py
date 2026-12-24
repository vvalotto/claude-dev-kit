"""Both repositories fulfil the same contract."""

from dataclasses import replace

import pytest

from app.datos.contacts.memoria import ContactRepositoryMemory
from app.datos.contacts.persistidor_json import ContactRepositoryJson
from app.general.contacts import Contact

ANA = Contact(nombre='Ana Muñoz', email='ana@example.com', telefono='555-1234')
EVA = Contact(nombre='Eva', email='eva@example.com', telefono='555-5678')


@pytest.fixture(params=['memoria', 'json'])
def repository(request, tmp_path):
    """Each implementation, empty."""
    if request.param == 'json':
        return ContactRepositoryJson(tmp_path / 'contacts.json')
    return ContactRepositoryMemory()


def test_starts_empty(repository):
    """There are no contacts at first."""
    assert repository.get_all() == []
    assert repository.get_by_id(1) is None


def test_create_assigns_consecutive_ids(repository):
    """The repository gives the IDs and keeps the order."""
    ana, eva = repository.create(ANA), repository.create(EVA)

    assert (ana.id, eva.id) == (1, 2)
    assert repository.get_all() == [ana, eva]


def test_update_replaces_only_that_contact(repository):
    """The other contacts do not change."""
    ana, eva = repository.create(ANA), repository.create(EVA)

    updated = repository.update(replace(ana, telefono='555-0000'))

    assert repository.get_all() == [updated, eva]


def test_delete(repository):
    """Delete says whether the contact existed."""
    ana = repository.create(ANA)

    assert repository.delete(ana.id) is True
    assert repository.delete(ana.id) is False
    assert repository.get_all() == []


def test_id_of_a_deleted_contact_is_not_reused(repository):
    """An old link never points to another person."""
    repository.delete(repository.create(ANA).id)

    assert repository.create(EVA).id == 2


def test_json_repository_survives_a_restart(tmp_path):
    """Another instance on the same file sees the contacts."""
    path = tmp_path / 'contacts.json'
    ana = ContactRepositoryJson(path).create(ANA)

    assert ContactRepositoryJson(path).get_all() == [ana]
