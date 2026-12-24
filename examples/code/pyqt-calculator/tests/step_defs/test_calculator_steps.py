"""Pasos de la historia US-001 (Calculadora)."""

from pytest_bdd import given, parsers, scenarios, then, when

scenarios("US-001-calculator.feature")


@given("la calculadora está abierta")
def open_calculator(calculator):
    """El panel está a la vista."""
    calculator.vista.show()


@given(parsers.parse('el display muestra "{number}"'))
def display_shows(press, number):
    """El usuario ya ingresó el número."""
    assert press(number) == number


@when(parsers.parse('el usuario ingresa "{number}"'))
@when(parsers.parse('el usuario presiona el botón "{number}"'))
def press_buttons(press, number):
    """Presiona los botones."""
    press(number)


@then(parsers.parse('el display debe mostrar "{text}"'))
def check_display(calculator, text):
    """El usuario ve el texto."""
    assert calculator.vista.display.text() == text
