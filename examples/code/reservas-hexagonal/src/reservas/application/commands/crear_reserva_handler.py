"""CommandHandler CrearReservaHandler del BC Reservas."""

from dataclasses import dataclass
from datetime import date, datetime, time
from typing import Callable

from reservas.domain.aggregates.reserva import Reserva
from reservas.domain.errors import ReservaSolapadaError
from reservas.domain.ports.publicador_eventos import PublicadorEventos
from reservas.domain.ports.reserva_repository import ReservaRepository
from reservas.domain.value_objects.fecha_reserva import FechaReserva
from reservas.domain.value_objects.rango_horario import RangoHorario

# ReservaSolapadaError forma parte del contrato del caso de uso: api/ la
# importa desde acá porque no puede importar domain/.
__all__ = ["CrearReservaComando", "CrearReservaHandler", "ReservaSolapadaError"]


@dataclass(frozen=True)
class CrearReservaComando:
    """Comando de entrada para crear una reserva."""

    recurso_id: str
    fecha: date
    hora_inicio: time
    hora_fin: time
    cliente_nombre: str


class CrearReservaHandler:
    """Orquesta la creación de una reserva.

    Sin lógica de negocio propia: delega las invariantes al aggregate
    y consulta el repositorio solo para verificar solapamientos. El reloj
    y el generador de ids llegan de afuera para que el dominio sea puro.
    """

    def __init__(
        self,
        repository: ReservaRepository,
        publicador: PublicadorEventos,
        reloj: Callable[[], datetime],
        nuevo_id: Callable[[], str],
    ) -> None:
        self._repository = repository
        self._publicador = publicador
        self._reloj = reloj
        self._nuevo_id = nuevo_id

    def handle(self, comando: CrearReservaComando) -> str:
        """Crea una reserva, la persiste y publica sus eventos.

        Returns:
            El id de la reserva creada.

        Raises:
            ReservaSolapadaError: Si el recurso ya está reservado en ese horario.
            ValueError: Si los datos violan una invariante del dominio.
        """
        fecha = FechaReserva(comando.fecha)
        horario = RangoHorario(comando.hora_inicio, comando.hora_fin)
        reserva = Reserva.crear(
            reserva_id=self._nuevo_id(),
            recurso_id=comando.recurso_id,
            fecha=fecha,
            horario=horario,
            cliente_nombre=comando.cliente_nombre,
            ahora=self._reloj(),
        )

        if self._repository.existe_solapamiento(comando.recurso_id, fecha, horario):
            raise ReservaSolapadaError(
                f"Ya existe una reserva para {comando.recurso_id} "
                f"el {fecha} que se superpone con el horario {horario}"
            )

        self._repository.guardar(reserva)
        for evento in reserva.eventos_pendientes():
            self._publicador.publicar(evento)

        return reserva.id
