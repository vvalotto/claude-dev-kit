"""In-memory contact repository."""

from dataclasses import replace
from typing import Dict, List, Optional

from app.general.contacts import Contact, ContactRepository


class ContactRepositoryMemory(ContactRepository):
    """Keep the contacts in a dictionary. They are lost when the app stops."""

    def __init__(self) -> None:
        self._contacts: Dict[int, Contact] = {}
        self._last_id = 0

    def get_all(self) -> List[Contact]:
        return list(self._contacts.values())

    def get_by_id(self, contact_id: int) -> Optional[Contact]:
        return self._contacts.get(contact_id)

    def create(self, contact: Contact) -> Contact:
        self._last_id += 1
        stored = replace(contact, id=self._last_id)
        self._contacts[self._last_id] = stored
        return stored

    def update(self, contact: Contact) -> Contact:
        self._contacts[contact.id] = contact
        return contact

    def delete(self, contact_id: int) -> bool:
        return self._contacts.pop(contact_id, None) is not None
