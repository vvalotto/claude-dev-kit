"""Reglas de la calculadora: cómo se escribe un número y cómo se opera."""

import operator
from collections.abc import Callable
from decimal import Context, Decimal, localcontext

MAX_DIGITS = 12

_OPERATIONS: dict[str, Callable[[Decimal, Decimal], Decimal]] = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
}


class DivisionByZeroError(Exception):
    """Se intentó dividir por cero."""


class CalculatorService:
    """Operaciones de la calculadora sobre números escritos como texto."""

    def append_digit(self, number: str, digit: str) -> str:
        """Agrega un dígito o el punto decimal a un número.

        Un segundo punto, o un dígito que no entra en el display, se ignora.

        Args:
            number: Número escrito hasta ahora.
            digit: Dígito de 0 a 9, o el punto.

        Returns:
            El número con el dígito agregado.
        """
        if digit == ".":
            return number if "." in number else number + digit
        if number == "0":
            return digit
        if len(number.replace(".", "")) >= MAX_DIGITS:
            return number
        return number + digit

    def calculate(self, left: str, operation: str, right: str) -> str:
        """Opera dos números en base decimal, así 0.1 + 0.2 da 0.3.

        Args:
            left: Primer operando.
            operation: Una de ``+``, ``-``, ``*``, ``/``.
            right: Segundo operando.

        Returns:
            El resultado, redondeado a los dígitos que entran en el display.

        Raises:
            DivisionByZeroError: Si se divide por cero.
        """
        divisor = Decimal(right)
        if operation == "/" and divisor == 0:
            raise DivisionByZeroError("Cannot divide by zero")
        with localcontext(Context(prec=MAX_DIGITS)):
            return _to_text(_OPERATIONS[operation](Decimal(left), divisor))


def _to_text(value: Decimal) -> str:
    """Escribe el número sin ceros de más; si es enorme o mínimo, con exponente."""
    normalized = (value + 0).normalize()
    if abs(normalized.adjusted()) < MAX_DIGITS:
        return f"{normalized:f}"
    return str(normalized)
