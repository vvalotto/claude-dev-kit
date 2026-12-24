"""Configuration of the web application."""
import os


class BaseConfig:
    """Values common to every environment, read from environment variables."""

    SECRET_KEY = os.environ.get('SECRET_KEY')
    API_BASE_URL = os.environ.get('API_BASE_URL', 'http://localhost:5050')
    API_TIMEOUT = float(os.environ.get('API_TIMEOUT', '5'))


class DevelopmentConfig(BaseConfig):
    """Local development: works without setting anything."""

    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret')


class ProductionConfig(BaseConfig):
    """Production: SECRET_KEY has to be set."""


class TestingConfig(BaseConfig):
    """Automated tests."""

    TESTING = True
    SECRET_KEY = 'test-secret'
    WTF_CSRF_ENABLED = False


CONFIGS = {'development': DevelopmentConfig, 'production': ProductionConfig}


def config_from_environment() -> type[BaseConfig]:
    """Return the configuration that WEBAPP_ENV names (development by default)."""
    return CONFIGS[os.environ.get('WEBAPP_ENV', 'development')]
