# Template: Test de Integración (una clase por arista de dependencia A → B)
#
# Se completa a partir de la sección '## Integración' de docs/plans/{US_ID}-test-design.md.
# Verifica que el módulo A usa correctamente al módulo B REAL: firma, tipos, efecto observable
# y manejo de las excepciones que B declara en su contrato. Entre módulos propios no hay dobles.
# Solo se sustituye el borde externo: red, terceros, reloj, azar. DB de prueba; archivos con tmp_path.
#
# Placeholders: {US_ID}, {ORIGEN}, {DESTINO}, {MODULE_PATH_ORIGEN}, {MODULE_PATH_DESTINO},
# {CLASE_ORIGEN}, {CLASE_DESTINO}, {Operacion}.
# Las líneas {SNIPPET:...} son opcionales: si el perfil no define el snippet, eliminá la línea.
# Un bloque que no aplica se reemplaza por un comentario `n/a — {motivo}`; no se deja vacío.

"""Tests de integración: {ORIGEN} usa {DESTINO}. Casos: docs/plans/{US_ID}-test-design.md"""

import pytest
from unittest.mock import Mock
{SNIPPET:test_imports}

from {MODULE_PATH_ORIGEN} import {CLASE_ORIGEN}
from {MODULE_PATH_DESTINO} import {CLASE_DESTINO}

pytestmark = pytest.mark.integration


@pytest.fixture
def destino():
    """Colaborador REAL. Si usa un recurso (DB de prueba, tmp_path), este fixture lo crea y lo limpia."""
    recurso = ...  # DB de prueba o tmp_path; no un doble del propio módulo
    yield {CLASE_DESTINO}(recurso)
    # limpieza del recurso


@pytest.fixture
def origen(destino):
    """Llamador real, conectado al colaborador real."""
    return {CLASE_ORIGEN}(destino)


class Test{CLASE_ORIGEN}Usa{CLASE_DESTINO}:
    """Arista {ORIGEN} → {DESTINO}."""

    # --- Camino feliz: firma, tipos y efecto observable ---

    def test_{Operacion}_produce_el_efecto_esperado(self, origen, destino):
        resultado = origen.{Operacion}(...)

        assert resultado == ...      # lo que A devuelve gracias a B real
        assert destino....           # efecto observable en B (estado persistido, archivo escrito)

    # --- Falla del contrato: excepción declarada por B, o salida inválida/vacía ---

    def test_{Operacion}_maneja_la_excepcion_del_colaborador(self, origen):
        with pytest.raises(...):     # lo que A debe hacer ante la excepción de B según el contrato
            origen.{Operacion}(...)

    # --- Borde externo (solo si la arista cruza uno): se sustituye y se verifica el manejo de su falla ---

    def test_{Operacion}_maneja_la_falla_del_borde_externo(self, origen, monkeypatch):
        monkeypatch.setattr(..., Mock(side_effect=TimeoutError))   # red, tercero o reloj

        with pytest.raises(...):
            origen.{Operacion}(...)
