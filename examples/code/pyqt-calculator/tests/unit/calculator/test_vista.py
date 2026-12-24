"""Tests unitarios de CalculatorVista."""

import pytest
from PyQt6.QtWidgets import QLineEdit, QPushButton

from app.presentacion.paneles.calculator import CalculatorModelo, CalculatorVista


@pytest.fixture
def vista(qtbot):
    """Vista sola, sin nada conectado."""
    widget = CalculatorVista()
    qtbot.addWidget(widget)
    return widget


@pytest.mark.parametrize(
    ("labels", "signal"), [("0123456789.", "digit_signal"), ("+-*/", "operation_signal")]
)
def test_buttons_emit_their_label(qtbot, vista, labels, signal):
    """Cada botón dice cuál es."""
    for label in labels:
        with qtbot.waitSignal(getattr(vista, signal), timeout=100) as emitted:
            vista.buttons[label].click()
        assert emitted.args == [label]


@pytest.mark.parametrize(("label", "signal"), [("=", "equals_signal"), ("C", "clear_signal")])
def test_action_buttons(qtbot, vista, label, signal):
    """Las acciones no llevan datos."""
    with qtbot.waitSignal(getattr(vista, signal), timeout=100):
        vista.buttons[label].click()


def test_shows_the_model(vista):
    """El display muestra lo que dice el modelo."""
    vista.update_from_model(CalculatorModelo(display="123"))

    assert vista.display.text() == "123"
    assert vista.display.isReadOnly()


def test_shows_errors(vista):
    """El error se distingue de un número."""
    vista.show_error("Cannot divide by zero")

    assert vista.display.text() == "Error: Cannot divide by zero"


def test_children_belong_to_the_panel(vista):
    """Qt libera los widgets junto con el panel."""
    children = [*vista.findChildren(QPushButton), *vista.findChildren(QLineEdit)]

    assert len(children) == 18
    assert all(child.parent() is vista for child in children)
