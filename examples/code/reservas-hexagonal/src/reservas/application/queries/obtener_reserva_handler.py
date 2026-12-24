"""QueryHandler ObtenerReservaHandler del BC Reservas."""

from dataclasses import dataclass
from datetime import date, time

from reservas.domain.errors import ReservaNoEncontradaError
from reservas.domain.ports.reserva_repository import ReservaRepository

# ReservaNoEncontradaError forma parte del contrato del caso de uso: api/ la
# importa desde acá porque no puede importar domain/.
__all__ = [
    "ObtenerReservaHandler",
    "ObtenerReservaQuery",
    "ReservaDTO",
    "ReservaNoEncontradaError",
]


@dataclass(frozen=True)
class ObtenerReservaQuery:
    """Query de entrada para obtener una reserva por id."""

    reserva_id: str


@dataclass(frozen=True)
class ReservaDTO:
    """Vista de solo lectura de una reserva, sin exponer el aggregate."""

    id: str
    recurso_id: str
    fecha: date
    hora_inicio: time
    hora_fin: time
    cliente_nombre: str
    estado: str


class ObtenerReservaHandler:
    """Lee una reserva del repositorio y la traduce a DTO.

    Sin side effects — solo lectura.
    """

    def __init__(self, repository: ReservaRepository) -> None:
        self._repository = repository

    def handle(self, query: ObtenerReservaQuery) -> ReservaDTO:
        """Devuelve el DTO de la reserva solicitada.

        Raises:
            ReservaNoEncontradaError: Si no existe una reserva con ese id.
        """
        reserva = self._repository.obtener_por_id(query.reserva_id)
        if reserva is None:
            raise ReservaNoEncontradaError(f"No existe la reserva {query.reserva_id}")

        return ReservaDTO(
            id=reserva.id,
            recurso_id=reserva.recurso_id,
            fecha=reserva.fecha.valor,
            hora_inicio=reserva.horario.hora_inicio,
            hora_fin=reserva.horario.hora_fin,
            cliente_nombre=reserva.cliente_nombre,
            estado=reserva.estado.value,
        )
