# Template: Step Definitions BDD (pytest-bdd) — genérico
# Estructura de referencia para los steps de un .feature en la Fase 6 (Validación BDD).
# Copiar a tests/step_defs/test_{slug}_steps.py y completar; no se ejecuta tal cual.
#
# Reglas:
# - El escenario entra por el punto de entrada público del sistema (fachada, API, UI).
# - Los módulos propios son reales; solo se sustituye el borde externo (red, terceros, reloj).
# - Los Then verifican resultados observables en el punto de entrada, no atributos internos.
#
# Placeholders: {US_ID}, {slug} (ruta del feature), {FEATURE_TITLE}, {PUNTO_DE_ENTRADA}.

"""Step definitions para {FEATURE_TITLE} ({US_ID})."""

import pytest
from pytest_bdd import scenarios, given, when, then, parsers

# Enlaza TODOS los escenarios del feature; no usar un @scenario por escenario.
scenarios("../features/{US_ID}-{slug}.feature")


@pytest.fixture
def context():
    """Estado compartido entre los steps de un mismo escenario."""
    return {}


@pytest.fixture
def sistema():
    """Punto de entrada público ya armado, con sus bordes externos sustituidos."""
    return {PUNTO_DE_ENTRADA}


# Cada step coincide con la redacción exacta del .feature.
@given("{precondición}")
def dado_precondicion(sistema, context):
    """Deja el sistema en el estado inicial descrito."""


@when(parsers.parse('{acción} "{valor}"'))
def cuando_accion(sistema, context, valor):
    """Ejecuta la acción del usuario a través del punto de entrada."""
    context["resultado"] = ...


@then(parsers.parse("{resultado esperado}"))
def entonces_resultado(context):
    """Verifica lo que el usuario puede observar."""
    assert context["resultado"] == ...
