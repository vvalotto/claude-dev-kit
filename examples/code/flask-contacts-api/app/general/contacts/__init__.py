"""Contacts feature: model, repository interface, service and exceptions."""

from app.general.contacts.contact import Contact
from app.general.contacts.exceptions import ContactNotFoundError, ContactValidationError
from app.general.contacts.repositorio import ContactRepository
from app.general.contacts.service import ContactService

__all__ = [
    'Contact',
    'ContactNotFoundError',
    'ContactRepository',
    'ContactService',
    'ContactValidationError',
]
