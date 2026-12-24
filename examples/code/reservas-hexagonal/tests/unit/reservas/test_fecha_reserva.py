"""Tests unitarios para FechaReserva."""

from datetime import date

import pytest

from reservas.domain.value_objects.fecha_reserva import FechaReserva


class TestEsAnteriorA:
    """Tests de la comparación con un día dado."""

    @pytest.mark.parametrize(
        ("dia", "esperado"),
        [
            (date(2030, 1, 14), False),
            (date(2030, 1, 15), False),
            (date(2030, 1, 16), True),
        ],
    )
    def test_compara_con_el_dia_recibido(self, dia, esperado):
        """Verifica el día previo, el mismo día y el siguiente."""
        assert FechaReserva(date(2030, 1, 15)).es_anterior_a(dia) is esperado


class TestIgualdad:
    """Tests de igualdad por valor."""

    def test_dos_fechas_iguales_son_iguales(self):
        """Verifica igualdad por valor, no por identidad."""
        assert FechaReserva(date(2030, 1, 15)) == FechaReserva(date(2030, 1, 15))

    def test_str_representa_iso(self):
        """Verifica que __str__ devuelve formato ISO."""
        assert str(FechaReserva(date(2030, 1, 15))) == "2030-01-15"
