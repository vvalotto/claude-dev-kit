"""Fixtures compartidas."""

import os

import pytest

# Sin pantalla, salvo que se pida otra cosa
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from app.presentacion.factory import crear_calculator  # noqa: E402 pylint: disable=wrong-import-position


@pytest.fixture
def calculator(qtbot):
    """Panel completo, creado como en la aplicación."""
    controlador = crear_calculator()
    qtbot.addWidget(controlador.vista)
    return controlador


@pytest.fixture
def press(calculator):
    """Presiona los botones de a uno, como el usuario."""

    def _press(labels: str) -> str:
        for label in labels:
            calculator.vista.buttons[label].click()
        return calculator.vista.display.text()

    return _press
