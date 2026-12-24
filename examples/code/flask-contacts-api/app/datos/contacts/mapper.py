"""Conversion between contacts and the rows of the JSON file."""

from typing import Any, Dict

from app.general.contacts import Contact


class ContactMapper:
    """Translate a contact to its stored form and back."""

    @staticmethod
    def to_model(row: Dict[str, Any]) -> Contact:
        """Build a contact from a stored row."""
        return Contact(
            id=row['id'],
            nombre=row['nombre'],
            email=row['email'],
            telefono=row['telefono'],
        )

    @staticmethod
    def to_row(contact: Contact) -> Dict[str, Any]:
        """Build the row to store from a contact."""
        return contact.to_dict()
