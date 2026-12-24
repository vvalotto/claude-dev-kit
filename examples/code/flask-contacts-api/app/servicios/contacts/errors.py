"""Translate errors into JSON responses."""

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from app.general.contacts import ContactNotFoundError, ContactValidationError


def register_error_handlers(app: Flask) -> None:
    """Register the error handlers in the application."""

    @app.errorhandler(ContactNotFoundError)
    def handle_not_found(error: ContactNotFoundError):
        return jsonify({'error': str(error)}), 404

    @app.errorhandler(ContactValidationError)
    def handle_validation(error: ContactValidationError):
        return jsonify({'error': str(error)}), 400

    @app.errorhandler(HTTPException)
    def handle_http(error: HTTPException):
        """Answer JSON, not HTML, when Flask itself rejects the request."""
        return jsonify({'error': error.description}), error.code
