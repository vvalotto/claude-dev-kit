"""Contact domain model."""

import re
from dataclasses import dataclass
from typing import Any, Mapping, Optional

from app.general.contacts.exceptions import ContactValidationError

# Simple email validation: text before and after the @, and a dot in the domain
_EMAIL_PATTERN = re.compile(r'[^@\s]+@[^@\s]+\.[^@\s]+')

EDITABLE_FIELDS = ('nombre', 'email', 'telefono')


@dataclass(frozen=True)
class Contact:
    """
    A contact of the agenda. It cannot exist with invalid data.

    Attributes:
        nombre: Contact name
        email: Contact email
        telefono: Contact phone number
        id: Unique identifier, given by the repository (None until stored)

    Raises:
        ContactValidationError: If a field is missing or the email is invalid
    """

    nombre: str
    email: str
    telefono: str
    id: Optional[int] = None

    def __post_init__(self) -> None:
        """Validate the invariants of a contact."""
        for field in EDITABLE_FIELDS:
            value = getattr(self, field)
            if not isinstance(value, str) or not value.strip():
                raise ContactValidationError(f'{field} is required')
        if not _EMAIL_PATTERN.fullmatch(self.email):
            raise ContactValidationError(f'Invalid email format: {self.email}')

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> 'Contact':
        """Create a contact, not stored yet, from external data."""
        return cls(**{field: data.get(field, '') for field in EDITABLE_FIELDS})

    def to_dict(self) -> dict[str, Any]:
        """Convert the contact to a dictionary."""
        return {
            'id': self.id,
            'nombre': self.nombre,
            'email': self.email,
            'telefono': self.telefono,
        }
