"""Flask application factory: the only place that joins the layers."""

import os
from typing import Any, Mapping, Optional

from flask import Flask

from app.datos.contacts.memoria import ContactRepositoryMemory
from app.datos.contacts.persistidor_json import ContactRepositoryJson
from app.general.contacts import ContactRepository, ContactService
from app.servicios.contacts.api import create_contacts_blueprint
from app.servicios.contacts.errors import register_error_handlers


def _create_contact_repository(config: Mapping[str, Any]) -> ContactRepository:
    """Choose the repository implementation from the configuration."""
    if config['CONTACTS_STORAGE'] == 'json':
        return ContactRepositoryJson(config['CONTACTS_FILE'])
    return ContactRepositoryMemory()


def create_app(config: Optional[Mapping[str, Any]] = None) -> Flask:
    """
    Create and configure the Flask application.

    Args:
        config: Values that override the default configuration

    Returns:
        Configured Flask application instance
    """
    app = Flask(__name__)
    app.json.ensure_ascii = False  # Allow UTF-8 in JSON responses
    app.config['CONTACTS_STORAGE'] = os.environ.get('CONTACTS_STORAGE', 'memoria')
    app.config['CONTACTS_FILE'] = os.environ.get('CONTACTS_FILE', 'contacts.json')
    app.config.update(config or {})

    service = ContactService(_create_contact_repository(app.config))
    app.register_blueprint(create_contacts_blueprint(service))
    register_error_handlers(app)

    @app.route('/health', methods=['GET'])
    def health_check():
        """Health check endpoint."""
        return {'status': 'healthy'}, 200

    return app
