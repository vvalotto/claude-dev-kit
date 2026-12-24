"""Punto de entrada de la calculadora."""

import sys

from PyQt6.QtWidgets import QApplication

from app.presentacion.factory import crear_calculator


def main() -> int:
    """Abre la calculadora y espera a que el usuario la cierre."""
    app = QApplication(sys.argv)
    calculator = crear_calculator()
    calculator.vista.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
