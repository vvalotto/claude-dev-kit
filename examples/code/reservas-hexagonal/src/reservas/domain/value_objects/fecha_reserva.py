"""ValueObject FechaReserva del BC Reservas."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class FechaReserva:
    """Fecha en la que se realiza una reserva.

    Inmutable y con igualdad por valor. No sabe qué día es hoy: quien
    necesite compararla con el presente le pasa el día.
    """

    valor: date

    def es_anterior_a(self, dia: date) -> bool:
        """Indica si la fecha de reserva es anterior al día dado."""
        return self.valor < dia

    def __str__(self) -> str:
        return self.valor.isoformat()
