"""Factory: el único lugar donde se crean y se conectan los paneles."""

from PyQt6.QtWidgets import QWidget

from app.dominio.calculator import CalculatorService

from .paneles.calculator import (
    CalculatorControlador,
    CalculatorModelo,
    CalculatorVista,
)


def crear_calculator(parent: QWidget | None = None) -> CalculatorControlador:
    """Crea el panel de la calculadora.

    Args:
        parent: Widget que contiene el panel.

    Returns:
        El controlador, ya conectado. Hay que guardarlo mientras se use el
        panel, que está en ``controlador.vista``.
    """
    return CalculatorControlador(
        CalculatorModelo(), CalculatorVista(parent), CalculatorService()
    )
