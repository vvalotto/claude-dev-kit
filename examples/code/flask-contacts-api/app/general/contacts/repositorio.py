"""Repository interface: what the domain needs from the storage."""

from abc import ABC, abstractmethod
from typing import List, Optional

from app.general.contacts.contact import Contact


class ContactRepository(ABC):
    """Contract that every contact storage implements."""

    @abstractmethod
    def get_all(self) -> List[Contact]:
        """Return all the contacts, ordered by ID."""

    @abstractmethod
    def get_by_id(self, contact_id: int) -> Optional[Contact]:
        """Return the contact, or None if it does not exist."""

    @abstractmethod
    def create(self, contact: Contact) -> Contact:
        """Store a new contact and return it with its ID."""

    @abstractmethod
    def update(self, contact: Contact) -> Contact:
        """Replace a stored contact with the same ID."""

    @abstractmethod
    def delete(self, contact_id: int) -> bool:
        """Delete a contact. Return False if it does not exist."""
