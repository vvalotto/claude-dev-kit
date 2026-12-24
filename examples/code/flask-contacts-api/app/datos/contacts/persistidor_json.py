"""Contact repository on a JSON file."""

import json
from dataclasses import replace
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from app.datos.contacts.mapper import ContactMapper
from app.general.contacts import Contact, ContactRepository


class ContactRepositoryJson(ContactRepository):
    """
    Keep the contacts in a JSON file, so they survive a restart.

    The file also keeps the last ID, so the ID of a deleted contact is
    never given again. Meant for a single process.
    """

    def __init__(self, path: Union[str, Path]) -> None:
        self._path = Path(path)

    def get_all(self) -> List[Contact]:
        return [ContactMapper.to_model(row) for row in self._read()['contacts']]

    def get_by_id(self, contact_id: int) -> Optional[Contact]:
        return next((c for c in self.get_all() if c.id == contact_id), None)

    def create(self, contact: Contact) -> Contact:
        data = self._read()
        data['last_id'] += 1
        stored = replace(contact, id=data['last_id'])
        data['contacts'].append(ContactMapper.to_row(stored))
        self._write(data)
        return stored

    def update(self, contact: Contact) -> Contact:
        data = self._read()
        data['contacts'] = [
            ContactMapper.to_row(contact) if row['id'] == contact.id else row
            for row in data['contacts']
        ]
        self._write(data)
        return contact

    def delete(self, contact_id: int) -> bool:
        data = self._read()
        remaining = [row for row in data['contacts'] if row['id'] != contact_id]
        if len(remaining) == len(data['contacts']):
            return False
        data['contacts'] = remaining
        self._write(data)
        return True

    def _read(self) -> Dict[str, Any]:
        if not self._path.exists():
            return {'last_id': 0, 'contacts': []}
        return json.loads(self._path.read_text(encoding='utf-8'))

    def _write(self, data: Dict[str, Any]) -> None:
        self._path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8'
        )
