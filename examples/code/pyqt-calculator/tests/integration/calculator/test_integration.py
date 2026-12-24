"""Tests de integración: el panel completo, desde los botones."""

import pytest
from PyQt6.QtWidgets import QWidget

from app.presentacion.factory import crear_calculator


@pytest.mark.parametrize(
    ("buttons", "display"),
    [
        ("5+3=", "8"),
        ("5+3-2=", "6"),
        ("5+-3=", "2"),
        ("5+3=2", "2"),
        ("5+3=*2=", "16"),
        ("5+=", "10"),
        ("5=", "5"),
        (".1+.2=", "0.3"),
        ("5+.5=", "5.5"),
        ("1.2.3", "1.23"),
        ("9*9C", "0"),
        ("8/0=", "Error: Cannot divide by zero"),
        ("8/0+", "Error: Cannot divide by zero"),
        ("8/0=5+1=", "6"),
    ],
)
def test_sequences(press, buttons, display):
    """Lo que el usuario ve después de cada secuencia de botones."""
    assert press(buttons) == display


def test_factory_uses_the_parent(qtbot):
    """El panel puede vivir dentro de otra ventana."""
    window = QWidget()
    qtbot.addWidget(window)

    assert crear_calculator(window).vista.parent() is window
