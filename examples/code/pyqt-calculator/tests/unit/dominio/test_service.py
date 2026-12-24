"""Tests unitarios de CalculatorService."""

import pytest

from app.dominio.calculator import CalculatorService, DivisionByZeroError


@pytest.fixture
def service():
    """Servicio a probar."""
    return CalculatorService()


@pytest.mark.parametrize(
    ("number", "digit", "expected"),
    [
        ("0", "5", "5"),
        ("0", "0", "0"),
        ("12", "3", "123"),
        ("0", ".", "0."),
        ("1.", "0", "1.0"),
        ("1.5", ".", "1.5"),
        ("12345678901", "2", "123456789012"),
        ("123456789012", "3", "123456789012"),
        ("12345678901.", "2", "12345678901.2"),
        ("123456789012", ".", "123456789012."),
    ],
)
def test_append_digit(service, number, digit, expected):
    """El número siempre queda bien escrito y entra en el display."""
    assert service.append_digit(number, digit) == expected


@pytest.mark.parametrize(
    ("left", "operation", "right", "expected"),
    [
        ("5", "+", "3", "8"),
        ("3", "-", "10", "-7"),
        ("4", "*", "6", "24"),
        ("15", "/", "3", "5"),
        ("7", "/", "2", "3.5"),
        ("0.1", "+", "0.2", "0.3"),
        ("1", "/", "3", "0.333333333333"),
        ("50", "*", "2", "100"),
        ("0", "*", "-5", "0"),
        ("5.", "+", "0.", "5"),
        ("999999999999", "+", "1", "1E+12"),
        ("99999999999", "+", "1", "100000000000"),
    ],
)
def test_calculate(service, left, operation, right, expected):
    """El resultado no tiene ceros de más ni errores de redondeo binario."""
    assert service.calculate(left, operation, right) == expected


@pytest.mark.parametrize("left", ["8", "0"])
@pytest.mark.parametrize("zero", ["0", "0.", "0.00"])
def test_divide_by_zero(service, left, zero):
    """Ninguna forma de escribir cero sirve como divisor."""
    with pytest.raises(DivisionByZeroError, match="Cannot divide by zero"):
        service.calculate(left, "/", zero)
