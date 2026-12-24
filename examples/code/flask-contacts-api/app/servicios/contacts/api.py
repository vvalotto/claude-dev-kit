"""Contacts endpoints - REST API routes."""

from typing import Any, Dict

from flask import Blueprint, jsonify, request

from app.general.contacts import ContactService, ContactValidationError


def _json_object() -> Dict[str, Any]:
    """Return the JSON object of the request body."""
    data = request.get_json()
    if not isinstance(data, dict) or not data:
        raise ContactValidationError('A JSON object with data is required')
    return data


def create_contacts_blueprint(service: ContactService) -> Blueprint:
    """Build the contacts routes on the service it receives."""
    bp = Blueprint('contacts', __name__, url_prefix='/api/contacts')

    @bp.route('', methods=['GET'])
    def get_contacts():
        """Get all contacts."""
        return jsonify([contact.to_dict() for contact in service.list_contacts()]), 200

    @bp.route('/<int:contact_id>', methods=['GET'])
    def get_contact(contact_id: int):
        """Get a contact by ID."""
        return jsonify(service.get_contact(contact_id).to_dict()), 200

    @bp.route('', methods=['POST'])
    def create_contact():
        """Create a contact."""
        return jsonify(service.create_contact(_json_object()).to_dict()), 201

    @bp.route('/<int:contact_id>', methods=['PUT'])
    def replace_contact(contact_id: int):
        """Replace every field of a contact."""
        contact = service.replace_contact(contact_id, _json_object())
        return jsonify(contact.to_dict()), 200

    @bp.route('/<int:contact_id>', methods=['PATCH'])
    def modify_contact(contact_id: int):
        """Change only the fields sent."""
        contact = service.modify_contact(contact_id, _json_object())
        return jsonify(contact.to_dict()), 200

    @bp.route('/<int:contact_id>', methods=['DELETE'])
    def delete_contact(contact_id: int):
        """Delete a contact."""
        service.delete_contact(contact_id)
        return '', 204

    return bp
