"""Domain exceptions of the contacts feature."""


class ContactValidationError(ValueError):
    """The data of a contact is not valid."""


class ContactNotFoundError(Exception):
    """There is no contact with the given ID."""

    def __init__(self, contact_id: int) -> None:
        super().__init__(f'Contact {contact_id} not found')
        self.contact_id = contact_id
