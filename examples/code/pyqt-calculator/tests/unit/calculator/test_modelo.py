"""Tests unitarios de CalculatorModelo."""

from dataclasses import FrozenInstanceError

import pytest

from app.presentacion.paneles.calculator import CalculatorModelo


def test_initial_state():
    """La calculadora arranca en cero, sin nada pendiente."""
    modelo = CalculatorModelo()

    assert modelo.display == "0"
    assert modelo.pending_operation is None
    assert modelo.waiting_for_operand is False


def test_is_immutable():
    """Un cambio de estado es un modelo nuevo."""
    with pytest.raises(FrozenInstanceError):
        CalculatorModelo().display = "5"
