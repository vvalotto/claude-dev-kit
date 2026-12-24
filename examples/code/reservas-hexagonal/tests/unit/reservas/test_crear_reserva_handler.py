"""Tests unitarios para CrearReservaHandler, con dobles de sus puertos."""

from datetime import datetime, time, timedelta, timezone
from unittest.mock import Mock, create_autospec

import pytest

from reservas.application.commands.crear_reserva_handler import (
    CrearReservaComando,
    CrearReservaHandler,
    ReservaSolapadaError,
)
from reservas.domain.events.reserva_creada import ReservaCreada
from reservas.domain.ports.publicador_eventos import PublicadorEventos
from reservas.domain.ports.reserva_repository import ReservaRepository

AHORA = datetime(2030, 1, 15, 9, 0, tzinfo=timezone.utc)


def _comando(**overrides) -> CrearReservaComando:
    defaults = {
        "recurso_id": "mesa-1",
        "fecha": AHORA.date() + timedelta(days=1),
        "hora_inicio": time(10, 0),
        "hora_fin": time(11, 0),
        "cliente_nombre": "Ana",
    }
    defaults.update(overrides)
    return CrearReservaComando(**defaults)


@pytest.fixture
def repository():
    """Doble del repositorio, sin reservas que se superpongan."""
    doble = create_autospec(ReservaRepository, instance=True)
    doble.existe_solapamiento.return_value = False
    return doble


@pytest.fixture
def publicador():
    """Doble del publicador de eventos."""
    return create_autospec(PublicadorEventos, instance=True)


@pytest.fixture
def handler(repository, publicador):
    """Handler con reloj e identificador fijos."""
    return CrearReservaHandler(
        repository, publicador, reloj=lambda: AHORA, nuevo_id=lambda: "reserva-1"
    )


class TestCrearReservaHandler:
    """Tests del caso de uso."""

    def test_guarda_la_reserva_y_devuelve_su_id(self, handler, repository):
        """Verifica que handle() persiste la reserva y devuelve el id generado."""
        assert handler.handle(_comando()) == "reserva-1"

        guardada = repository.guardar.call_args.args[0]
        assert guardada.id == "reserva-1"
        assert guardada.cliente_nombre == "Ana"

    def test_publica_el_evento_despues_de_guardar(self, handler, repository, publicador):
        """Verifica el orden: primero se persiste, después se publica."""
        orden = Mock()
        orden.attach_mock(repository.guardar, "guardar")
        orden.attach_mock(publicador.publicar, "publicar")

        handler.handle(_comando())

        assert [llamada[0] for llamada in orden.mock_calls] == ["guardar", "publicar"]
        evento = publicador.publicar.call_args.args[0]
        assert isinstance(evento, ReservaCreada)
        assert evento.ocurrido_en == AHORA

    def test_rechaza_una_reserva_solapada(self, handler, repository, publicador):
        """Verifica que un solapamiento no guarda ni publica nada."""
        repository.existe_solapamiento.return_value = True

        with pytest.raises(ReservaSolapadaError):
            handler.handle(_comando())

        repository.guardar.assert_not_called()
        publicador.publicar.assert_not_called()

    def test_rechaza_una_fecha_pasada_segun_el_reloj(self, handler, repository):
        """Verifica que usa el reloj recibido para decidir qué es pasado."""
        with pytest.raises(ValueError):
            handler.handle(_comando(fecha=AHORA.date() - timedelta(days=1)))

        repository.guardar.assert_not_called()
