"""Unit tests for the configuration of the application."""
import pytest

from webapp import create_app
from webapp.config import (
    BaseConfig,
    DevelopmentConfig,
    ProductionConfig,
    config_from_environment,
)


def test_development_is_the_default(monkeypatch):
    """Without WEBAPP_ENV the application runs in development."""
    monkeypatch.delenv('WEBAPP_ENV', raising=False)

    assert config_from_environment() is DevelopmentConfig


def test_environment_chooses_production(monkeypatch):
    """WEBAPP_ENV names the configuration."""
    monkeypatch.setenv('WEBAPP_ENV', 'production')

    assert config_from_environment() is ProductionConfig


def test_secret_key_is_required():
    """The application does not start with a guessable key."""

    class WithoutKey(BaseConfig):
        """Production without SECRET_KEY."""

        SECRET_KEY = None

    with pytest.raises(RuntimeError, match='SECRET_KEY'):
        create_app(WithoutKey)
