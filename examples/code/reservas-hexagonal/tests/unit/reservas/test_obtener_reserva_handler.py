"""Tests unitarios para ObtenerReservaHandler, con un doble del repositorio."""

from datetime import date, time
from unittest.mock import create_autospec

import pytest

from reservas.application.queries.obtener_reserva_handler import (
    ObtenerReservaHandler,
    ObtenerReservaQuery,
    ReservaDTO,
    ReservaNoEncontradaError,
)
from reservas.domain.aggregates.reserva import Reserva
from reservas.domain.ports.reserva_repository import ReservaRepository
from reservas.domain.value_objects.fecha_reserva import FechaReserva
from reservas.domain.value_objects.rango_horario import RangoHorario


@pytest.fixture
def repository():
    """Doble del repositorio."""
    return create_autospec(ReservaRepository, instance=True)


class TestObtenerReservaHandler:
    """Tests de la query ObtenerReservaHandler."""

    def test_devuelve_dto_de_reserva_existente(self, repository):
        """Verifica que traduce el aggregate a un DTO de datos simples."""
        repository.obtener_por_id.return_value = Reserva(
            reserva_id="reserva-1",
            recurso_id="mesa-1",
            fecha=FechaReserva(date(2030, 1, 16)),
            horario=RangoHorario(time(10, 0), time(11, 0)),
            cliente_nombre="Ana",
        )

        dto = ObtenerReservaHandler(repository).handle(ObtenerReservaQuery("reserva-1"))

        assert dto == ReservaDTO(
            id="reserva-1",
            recurso_id="mesa-1",
            fecha=date(2030, 1, 16),
            hora_inicio=time(10, 0),
            hora_fin=time(11, 0),
            cliente_nombre="Ana",
            estado="CONFIRMADA",
        )

    def test_falla_si_no_existe(self, repository):
        """Verifica que informa con un error propio que la reserva no existe."""
        repository.obtener_por_id.return_value = None

        with pytest.raises(ReservaNoEncontradaError):
            ObtenerReservaHandler(repository).handle(ObtenerReservaQuery("no-existe"))
