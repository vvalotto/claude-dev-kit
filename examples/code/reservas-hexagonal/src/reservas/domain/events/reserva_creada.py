"""DomainEvent ReservaCreada del BC Reservas."""

from dataclasses import dataclass
from datetime import date, datetime, time


@dataclass(frozen=True)
class ReservaCreada:
    """Describe que una reserva fue creada en el dominio.

    Inmutable — todos los campos son de solo lectura tras la construcción.
    """

    reserva_id: str
    recurso_id: str
    fecha: date
    hora_inicio: time
    hora_fin: time
    ocurrido_en: datetime
