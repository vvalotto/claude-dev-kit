# Template: Step Definitions BDD — perfil fastapi-rest
# Estructura de referencia para los steps de un .feature de API REST en la Fase 6.
# Copiar a tests/step_defs/test_{slug}_steps.py y completar; no se ejecuta tal cual.
#
# Reglas:
# - El punto de entrada es la API HTTP: los steps llaman endpoints, no servicios ni repositorios.
# - Los módulos propios son reales; base de datos de prueba y terceros sustituidos.
# - Los Then verifican código HTTP y cuerpo de la respuesta, no tablas ni clases internas.
#
# Placeholders: {US_ID}, {slug}, {FEATURE_TITLE}, {APP_IMPORT_PATH} (módulo con la instancia FastAPI).

"""Step definitions para {FEATURE_TITLE} ({US_ID})."""

import pytest
from fastapi.testclient import TestClient
from pytest_bdd import scenarios, given, when, then, parsers

from {APP_IMPORT_PATH} import app

# Enlaza TODOS los escenarios del feature; no usar un @scenario por escenario.
scenarios("../features/{US_ID}-{slug}.feature")


@pytest.fixture
def context():
    """Estado compartido entre steps: última respuesta, ids creados, etc."""
    return {"response": None}


@pytest.fixture
def client():
    """Cliente HTTP contra la app, con la base de prueba del conftest y los terceros sustituidos."""
    with TestClient(app) as test_client:
        yield test_client


@given("{precondición del escenario}")
def dado_precondicion(client, context):
    """Prepara el estado inicial llamando a la API (no escribiendo en la base)."""


@when(parsers.re(r'se envía una petición (?P<method>GET|POST|PUT|PATCH|DELETE) a "(?P<endpoint>[^"]+)"$'))
def peticion_sin_cuerpo(client, context, method, endpoint):
    context["response"] = client.request(method, endpoint)


@when(parsers.re(r'se envía una petición (?P<method>POST|PUT|PATCH) a "(?P<endpoint>[^"]+)" con:'))
def peticion_con_cuerpo(client, context, method, endpoint, datatable):
    """El cuerpo sale de la tabla campo/valor del escenario."""
    body = {row[0]: row[1] for row in datatable[1:]}
    context["response"] = client.request(method, endpoint, json=body)


@then(parsers.parse("la respuesta tiene código de estado {status:d}"))
def codigo_de_estado(context, status):
    assert context["response"].status_code == status


@then(parsers.parse('el JSON de respuesta contiene "{field}" con valor "{value}"'))
def campo_del_json(context, field, value):
    data = context["response"].json()
    assert field in data
    assert str(data[field]) == value

# Los escenarios negativos verifican también el cuerpo del error (por ejemplo el campo "detail").
