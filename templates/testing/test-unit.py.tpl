# Template: Test Unitario (una clase por método bajo test)
#
# Se completa a partir de docs/plans/{US_ID}-test-design.md. Un test unitario prueba una
# función o método aislado: todo colaborador externo (repositorio, servicio, cliente, sesión
# de DB, widget, reloj, archivo) va reemplazado por un doble. Lo que necesita algo real es
# de la Fase 5.
#
# Placeholders: {COMPONENT_NAME}, {N} (tarea), {US_ID}, {MODULE_PATH}, {CLASS_NAME}, {Metodo}.
# Las líneas {SNIPPET:...} son opcionales: si el perfil no define el snippet, eliminá la línea.
# Cada bloque que no aplique se reemplaza por un comentario `n/a — {motivo}`; no se deja vacío.
# Los métodos marcados `trivial` en la tabla de diseño no llevan clase de test.

"""Tests unitarios de {COMPONENT_NAME} (tarea T{N}). Casos: docs/plans/{US_ID}-test-design.md"""

import pytest
from unittest.mock import Mock
{SNIPPET:test_imports}

from {MODULE_PATH} import {CLASS_NAME}

{SNIPPET:test_fixtures}

@pytest.fixture
def componente():
    """Instancia bajo test, con sus colaboradores reemplazados por dobles."""
    colaborador = Mock()
    return {CLASS_NAME}(colaborador)  # ajustar a la firma real del contrato


class Test{Metodo}:
    """Tests unitarios de {CLASS_NAME}.{Metodo}."""

    # --- Caja negra: particiones de equivalencia (Fase 3, antes de implementar) ---

    @pytest.mark.parametrize(
        "entrada, esperado",
        [
            pytest.param(..., ..., id="particion_valida_a"),
            pytest.param(..., ..., id="particion_valida_b"),
        ],
    )
    def test_particiones_validas(self, componente, entrada, esperado):
        resultado = componente.{Metodo}(entrada)

        assert resultado == esperado

    @pytest.mark.parametrize(
        "entrada",
        [pytest.param(..., id="particion_invalida_a")],
    )
    def test_particiones_invalidas_lanzan_error(self, componente, entrada):
        with pytest.raises(...):  # la excepción declarada en el contrato
            componente.{Metodo}(entrada)

    # --- Caja negra: valores límite (solo si el dominio de entrada es ordenado) ---

    @pytest.mark.parametrize(
        "valor, es_valido",
        [
            pytest.param(..., False, id="limite_inferior_menos_1"),
            pytest.param(..., True, id="limite_inferior"),
            pytest.param(..., True, id="limite_superior"),
            pytest.param(..., False, id="limite_superior_mas_1"),
        ],
    )
    def test_valores_limite(self, componente, valor, es_valido):
        ...

    # --- Caja blanca: un test por rama, excepción o ciclo sin ejercer (Fase 4) ---

    def test_rama_{descripcion}(self, componente):
        ...
