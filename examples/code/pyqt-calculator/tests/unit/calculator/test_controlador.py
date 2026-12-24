"""Tests unitarios de CalculatorControlador, con dobles de la vista y el servicio."""

from unittest.mock import MagicMock, create_autospec

import pytest

from app.dominio.calculator import CalculatorService, DivisionByZeroError
from app.presentacion.paneles.calculator import CalculatorControlador, CalculatorModelo


@pytest.fixture
def vista():
    """Doble de la vista: guarda lo que se le pide mostrar."""
    return MagicMock(
        spec=[
            "digit_signal",
            "operation_signal",
            "equals_signal",
            "clear_signal",
            "update_from_model",
            "show_error",
        ]
    )


@pytest.fixture
def service():
    """Doble del servicio."""
    return create_autospec(CalculatorService, instance=True)


def _emit(vista, signal, *args):
    """Llama a lo que se conectó a la señal."""
    getattr(vista, signal).connect.call_args.args[0](*args)


def _crear(vista, service, **state):
    return CalculatorControlador(CalculatorModelo(**state), vista, service)


def test_shows_the_initial_state(vista, service):
    """El panel no arranca vacío."""
    controlador = _crear(vista, service)

    vista.update_from_model.assert_called_once_with(controlador.modelo)


@pytest.mark.parametrize(("waiting", "number"), [(False, "12"), (True, "0")])
def test_digit_continues_or_starts_a_number(vista, service, waiting, number):
    """Después de una operación, el dígito empieza un número nuevo."""
    controlador = _crear(vista, service, display="12", waiting_for_operand=waiting)
    service.append_digit.return_value = "result"

    _emit(vista, "digit_signal", "3")

    service.append_digit.assert_called_once_with(number, "3")
    assert controlador.modelo == CalculatorModelo(display="result")
    vista.update_from_model.assert_called_with(controlador.modelo)


def test_operation_stays_pending(vista, service):
    """Todavía falta el segundo operando."""
    controlador = _crear(vista, service, display="5")

    _emit(vista, "operation_signal", "+")

    service.calculate.assert_not_called()
    assert controlador.modelo == CalculatorModelo("5", "5", "+", True)


def test_second_operation_resolves_the_first(vista, service):
    """En 5 + 3 -, la suma se resuelve antes de restar."""
    controlador = _crear(
        vista, service, display="3", pending_value="5", pending_operation="+"
    )
    service.calculate.return_value = "8"

    _emit(vista, "operation_signal", "-")

    service.calculate.assert_called_once_with("5", "+", "3")
    assert controlador.modelo == CalculatorModelo("8", "8", "-", True)


def test_operation_can_be_changed(vista, service):
    """En 5 + -, el usuario corrigió la operación."""
    controlador = _crear(vista, service)
    _emit(vista, "operation_signal", "+")

    _emit(vista, "operation_signal", "-")

    service.calculate.assert_not_called()
    assert controlador.modelo.pending_operation == "-"


def test_equals_without_operation_does_nothing(vista, service):
    """No hay nada que calcular."""
    controlador = _crear(vista, service, display="5")

    _emit(vista, "equals_signal")

    service.calculate.assert_not_called()
    assert controlador.modelo == CalculatorModelo(display="5")


def test_clear(vista, service):
    """No queda nada de lo anterior."""
    controlador = _crear(
        vista, service, display="3", pending_value="5", pending_operation="+"
    )

    _emit(vista, "clear_signal")

    assert controlador.modelo == CalculatorModelo()


@pytest.mark.parametrize(("signal", "args"), [("equals_signal", ()), ("operation_signal", ("+",))])
def test_error_is_shown_and_the_state_restarts(vista, service, signal, args):
    """El error es lo último que se muestra, y no deja nada pendiente."""
    controlador = _crear(
        vista, service, display="0", pending_value="8", pending_operation="/"
    )
    service.calculate.side_effect = DivisionByZeroError("message")

    _emit(vista, signal, *args)

    assert vista.method_calls[-1] == ("show_error", ("message",))
    assert controlador.modelo == CalculatorModelo()
