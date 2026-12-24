"""Controlador del panel: une las señales de la vista con el dominio."""

from dataclasses import replace

from app.dominio.calculator import CalculatorService, DivisionByZeroError

from .modelo import CalculatorModelo
from .vista import CalculatorVista


class CalculatorControlador:
    """Coordina la vista, el estado y el servicio de la calculadora."""

    def __init__(
        self,
        modelo: CalculatorModelo,
        vista: CalculatorVista,
        service: CalculatorService,
    ):
        """Conecta las señales de la vista y muestra el estado inicial.

        Args:
            modelo: Estado inicial.
            vista: Panel que se controla.
            service: Reglas de la calculadora.
        """
        self.modelo = modelo
        self.vista = vista
        self._service = service

        vista.digit_signal.connect(self._on_digit)
        vista.operation_signal.connect(self._on_operation)
        vista.equals_signal.connect(self._on_equals)
        vista.clear_signal.connect(self._on_clear)
        vista.update_from_model(modelo)

    def _on_digit(self, digit: str) -> None:
        """Agrega el dígito al número, o empieza uno nuevo."""
        number = "0" if self.modelo.waiting_for_operand else self.modelo.display
        self._update(
            display=self._service.append_digit(number, digit),
            waiting_for_operand=False,
        )

    def _on_operation(self, operation: str) -> None:
        """Deja la operación pendiente; si ya había una completa, la resuelve."""
        if not self.modelo.waiting_for_operand and not self._resolve_pending():
            return
        self._update(
            pending_value=self.modelo.display,
            pending_operation=operation,
            waiting_for_operand=True,
        )

    def _on_equals(self) -> None:
        """Muestra el resultado de la operación pendiente."""
        self._resolve_pending()

    def _on_clear(self) -> None:
        """Vuelve al estado inicial."""
        self.modelo = CalculatorModelo()
        self.vista.update_from_model(self.modelo)

    def _resolve_pending(self) -> bool:
        """Resuelve la operación pendiente, si hay.

        Returns:
            False si no se pudo calcular; el panel queda con el error a la vista.
        """
        if self.modelo.pending_operation is None:
            return True
        try:
            result = self._service.calculate(
                self.modelo.pending_value,
                self.modelo.pending_operation,
                self.modelo.display,
            )
        except DivisionByZeroError as error:
            self._on_clear()
            self.vista.show_error(str(error))
            return False
        self._update(display=result, pending_operation=None, waiting_for_operand=True)
        return True

    def _update(self, **changes: object) -> None:
        """Reemplaza el estado y refresca la vista."""
        self.modelo = replace(self.modelo, **changes)
        self.vista.update_from_model(self.modelo)
