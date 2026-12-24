"""Vista del panel: el display, los botones y las señales que emiten."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QGridLayout, QLineEdit, QPushButton, QVBoxLayout, QWidget

from .modelo import CalculatorModelo

# Etiqueta, fila, columna y columnas que ocupa
_BUTTONS = [
    ("7", 0, 0, 1), ("8", 0, 1, 1), ("9", 0, 2, 1), ("/", 0, 3, 1),
    ("4", 1, 0, 1), ("5", 1, 1, 1), ("6", 1, 2, 1), ("*", 1, 3, 1),
    ("1", 2, 0, 1), ("2", 2, 1, 1), ("3", 2, 2, 1), ("-", 2, 3, 1),
    ("0", 3, 0, 1), (".", 3, 1, 1), ("=", 3, 2, 1), ("+", 3, 3, 1),
    ("C", 4, 0, 4),
]  # fmt: skip


class CalculatorVista(QWidget):
    """Panel de la calculadora.

    Signals:
        digit_signal(str): El usuario ingresó un dígito o el punto.
        operation_signal(str): El usuario eligió una operación.
        equals_signal(): El usuario pidió el resultado.
        clear_signal(): El usuario pidió empezar de nuevo.
    """

    digit_signal = pyqtSignal(str)
    operation_signal = pyqtSignal(str)
    equals_signal = pyqtSignal()
    clear_signal = pyqtSignal()

    def __init__(self, parent: QWidget | None = None):
        """Construye el panel.

        Args:
            parent: Widget que lo contiene.
        """
        super().__init__(parent)
        self.setWindowTitle("Calculadora Simple")
        self.setFixedSize(300, 420)

        self.display = QLineEdit(self)
        self.display.setReadOnly(True)
        self.display.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.display.setFont(QFont("Arial", 16))
        self.display.setFixedHeight(50)
        self.buttons = {label: self._create_button(label) for label, *_ in _BUTTONS}

        grid = QGridLayout()
        for label, row, column, column_span in _BUTTONS:
            grid.addWidget(self.buttons[label], row, column, 1, column_span)
        layout = QVBoxLayout(self)
        layout.addWidget(self.display)
        layout.addLayout(grid)

    def update_from_model(self, modelo: CalculatorModelo) -> None:
        """Muestra el estado del panel.

        Args:
            modelo: Estado a mostrar.
        """
        self.display.setText(modelo.display)

    def show_error(self, message: str) -> None:
        """Muestra un error en el display.

        Args:
            message: Mensaje para el usuario.
        """
        self.display.setText(f"Error: {message}")

    def _create_button(self, label: str) -> QPushButton:
        """Crea un botón que emite la señal de su acción."""
        button = QPushButton(label, self)
        button.setFont(QFont("Arial", 16))
        button.setFixedHeight(60)
        button.clicked.connect(lambda: self._emit_action(label))
        return button

    def _emit_action(self, label: str) -> None:
        """Traduce el botón presionado a la intención del usuario."""
        if label == "=":
            self.equals_signal.emit()
        elif label == "C":
            self.clear_signal.emit()
        elif label in "+-*/":
            self.operation_signal.emit(label)
        else:
            self.digit_signal.emit(label)
