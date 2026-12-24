"""Modelo del panel: el estado de la calculadora."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CalculatorModelo:
    """Estado inmutable del panel.

    Attributes:
        display: Número que se está mostrando.
        pending_value: Primer operando de la operación pendiente.
        pending_operation: Operación que espera el segundo operando, si hay.
        waiting_for_operand: Si el próximo dígito empieza un número nuevo.
    """

    display: str = "0"
    pending_value: str = "0"
    pending_operation: str | None = None
    waiting_for_operand: bool = False
