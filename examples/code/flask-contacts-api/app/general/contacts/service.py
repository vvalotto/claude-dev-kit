"""Contacts use cases."""

from dataclasses import replace
from typing import Any, List, Mapping

from app.general.contacts.contact import EDITABLE_FIELDS, Contact
from app.general.contacts.exceptions import ContactNotFoundError
from app.general.contacts.repositorio import ContactRepository


class ContactService:
    """Manage contacts on whatever repository it receives."""

    def __init__(self, repository: ContactRepository) -> None:
        self._repository = repository

    def list_contacts(self) -> List[Contact]:
        """Return all the contacts."""
        return self._repository.get_all()

    def get_contact(self, contact_id: int) -> Contact:
        """
        Return a contact.

        Raises:
            ContactNotFoundError: If the contact does not exist
        """
        contact = self._repository.get_by_id(contact_id)
        if contact is None:
            raise ContactNotFoundError(contact_id)
        return contact

    def create_contact(self, data: Mapping[str, Any]) -> Contact:
        """
        Create a contact.

        Raises:
            ContactValidationError: If the data is not valid
        """
        return self._repository.create(Contact.from_dict(data))

    def replace_contact(self, contact_id: int, data: Mapping[str, Any]) -> Contact:
        """
        Replace every field of a contact (PUT).

        Raises:
            ContactNotFoundError: If the contact does not exist
            ContactValidationError: If the data is not valid
        """
        self.get_contact(contact_id)
        return self._repository.update(replace(Contact.from_dict(data), id=contact_id))

    def modify_contact(self, contact_id: int, data: Mapping[str, Any]) -> Contact:
        """
        Change only the fields present in data (PATCH).

        Raises:
            ContactNotFoundError: If the contact does not exist
            ContactValidationError: If the data is not valid
        """
        changes = {field: data[field] for field in EDITABLE_FIELDS if field in data}
        return self._repository.update(replace(self.get_contact(contact_id), **changes))

    def delete_contact(self, contact_id: int) -> None:
        """
        Delete a contact.

        Raises:
            ContactNotFoundError: If the contact does not exist
        """
        if not self._repository.delete(contact_id):
            raise ContactNotFoundError(contact_id)
