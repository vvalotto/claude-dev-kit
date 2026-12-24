"""Tests unitarios para el Aggregate Reserva."""

from datetime import datetime, time, timedelta, timezone

import pytest

from reservas.domain.aggregates.reserva import EstadoReserva, Reserva
from reservas.domain.events.reserva_creada import ReservaCreada
from reservas.domain.value_objects.fecha_reserva import FechaReserva
from reservas.domain.value_objects.rango_horario import RangoHorario

AHORA = datetime(2030, 1, 15, 9, 0, tzinfo=timezone.utc)
HOY = AHORA.date()


def _fecha_futura() -> FechaReserva:
    return FechaReserva(HOY + timedelta(days=1))


def _horario() -> RangoHorario:
    return RangoHorario(time(10, 0), time(11, 0))


class TestCreacion:
    """Tests de creación e inicialización."""

    def test_crear_reserva_queda_confirmada(self):
        """Verifica que una reserva nueva queda en estado CONFIRMADA."""
        reserva = Reserva.crear(
            reserva_id="reserva-1",
            recurso_id="mesa-1",
            fecha=_fecha_futura(),
            horario=_horario(),
            cliente_nombre="Ana",
            ahora=AHORA,
        )

        assert reserva.estado == EstadoReserva.CONFIRMADA
        assert reserva.id == "reserva-1"

    def test_crear_emite_evento_reserva_creada(self):
        """Verifica que crear() registra un DomainEvent ReservaCreada."""
        reserva = Reserva.crear(
            reserva_id="reserva-1",
            recurso_id="mesa-1",
            fecha=_fecha_futura(),
            horario=_horario(),
            cliente_nombre="Ana",
            ahora=AHORA,
        )

        eventos = reserva.eventos_pendientes()

        assert len(eventos) == 1
        assert isinstance(eventos[0], ReservaCreada)
        assert eventos[0].reserva_id == reserva.id
        assert eventos[0].ocurrido_en == AHORA

    def test_eventos_pendientes_se_limpian_tras_leerlos(self):
        """Verifica que eventos_pendientes() vacía la lista interna."""
        reserva = Reserva.crear(
            reserva_id="reserva-1",
            recurso_id="mesa-1",
            fecha=_fecha_futura(),
            horario=_horario(),
            cliente_nombre="Ana",
            ahora=AHORA,
        )
        reserva.eventos_pendientes()

        assert reserva.eventos_pendientes() == []


class TestValidacion:
    """Tests de validación de datos y errores."""

    def test_rechaza_recurso_id_vacio(self):
        """Verifica que rechaza un recurso_id vacío."""
        with pytest.raises(ValueError):
            Reserva.crear(
                reserva_id="reserva-1",
                recurso_id="",
                fecha=_fecha_futura(),
                horario=_horario(),
                cliente_nombre="Ana",
                ahora=AHORA,
            )

    def test_rechaza_cliente_nombre_vacio(self):
        """Verifica que rechaza un cliente_nombre vacío."""
        with pytest.raises(ValueError):
            Reserva.crear(
                reserva_id="reserva-1",
                recurso_id="mesa-1",
                fecha=_fecha_futura(),
                horario=_horario(),
                cliente_nombre="",
                ahora=AHORA,
            )


    def test_rechaza_fecha_pasada(self):
        """Verifica que el día anterior a hoy es rechazado."""
        with pytest.raises(ValueError):
            Reserva.crear(
                reserva_id="reserva-1",
                recurso_id="mesa-1",
                fecha=FechaReserva(HOY - timedelta(days=1)),
                horario=_horario(),
                cliente_nombre="Ana",
                ahora=AHORA,
            )

    def test_acepta_fecha_de_hoy(self):
        """Verifica el valor límite: hoy es una fecha válida."""
        reserva = Reserva.crear(
            reserva_id="reserva-1",
            recurso_id="mesa-1",
            fecha=FechaReserva(HOY),
            horario=_horario(),
            cliente_nombre="Ana",
            ahora=AHORA,
        )

        assert reserva.fecha == FechaReserva(HOY)


class TestMetodos:
    """Tests de métodos públicos."""

    def test_cancelar_reserva_confirmada(self):
        """Verifica que cancelar() cambia el estado a CANCELADA."""
        reserva = Reserva.crear(
            reserva_id="reserva-1",
            recurso_id="mesa-1",
            fecha=_fecha_futura(),
            horario=_horario(),
            cliente_nombre="Ana",
            ahora=AHORA,
        )

        reserva.cancelar()

        assert reserva.estado == EstadoReserva.CANCELADA

    def test_cancelar_reserva_ya_cancelada_falla(self):
        """Verifica que no se puede cancelar dos veces la misma reserva."""
        reserva = Reserva.crear(
            reserva_id="reserva-1",
            recurso_id="mesa-1",
            fecha=_fecha_futura(),
            horario=_horario(),
            cliente_nombre="Ana",
            ahora=AHORA,
        )
        reserva.cancelar()

        with pytest.raises(ValueError):
            reserva.cancelar()

    def test_se_solapa_con_misma_fecha_y_horario(self):
        """Verifica que detecta solapamiento con la misma fecha y horario."""
        fecha = _fecha_futura()
        horario = _horario()
        reserva = Reserva.crear(
            reserva_id="reserva-1",
            recurso_id="mesa-1",
            fecha=fecha,
            horario=horario,
            cliente_nombre="Ana",
            ahora=AHORA,
        )

        assert reserva.se_solapa_con(fecha, horario) is True

    def test_no_se_solapa_con_fecha_distinta(self):
        """Verifica que no hay solapamiento si la fecha es distinta."""
        reserva = Reserva.crear(
            reserva_id="reserva-1",
            recurso_id="mesa-1",
            fecha=_fecha_futura(),
            horario=_horario(),
            cliente_nombre="Ana",
            ahora=AHORA,
        )
        otra_fecha = FechaReserva(HOY + timedelta(days=2))

        assert reserva.se_solapa_con(otra_fecha, _horario()) is False
