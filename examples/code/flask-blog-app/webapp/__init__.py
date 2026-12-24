"""Application factory for the blog web application."""
from flask import Flask, render_template

from webapp import helpers
from webapp.api_client import BackendError
from webapp.config import BaseConfig, config_from_environment
from webapp.routes import main_bp


def create_app(config: type[BaseConfig] | None = None) -> Flask:
    """
    Create and configure the Flask application.

    Args:
        config: Configuration class. By default, the one WEBAPP_ENV names

    Returns:
        Configured Flask application instance

    Raises:
        RuntimeError: If there is no SECRET_KEY
    """
    app = Flask(__name__)
    app.config.from_object(config or config_from_environment())
    if not app.config['SECRET_KEY']:
        raise RuntimeError('SECRET_KEY is not set')

    app.add_template_filter(helpers.format_datetime)
    app.add_template_filter(helpers.excerpt)
    app.register_blueprint(main_bp)

    @app.errorhandler(404)
    def page_not_found(_error):
        """Show the error page of an unknown address."""
        return render_template('errors/404.html'), 404

    @app.errorhandler(BackendError)
    def backend_unavailable(error: BackendError):
        """Tell the user that the backend failed, and log why."""
        app.logger.error('Backend error: %s', error)
        return render_template('errors/503.html'), 503

    return app
