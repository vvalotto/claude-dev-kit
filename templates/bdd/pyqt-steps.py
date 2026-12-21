# Template: Step Definitions BDD — perfil pyqt-mvc (pytest-qt)
# Estructura de referencia para los steps de un .feature de UI PyQt6 en la Fase 6.
# Copiar a tests/step_defs/test_{slug}_steps.py y completar; no se ejecuta tal cual.
#
# Reglas:
# - El punto de entrada es la ventana: los steps interactúan con widgets como el usuario.
# - Modelo, vista y controlador son reales; solo se sustituyen servicios externos.
# - Los Then verifican lo que se ve en pantalla, no el estado del modelo.
# - Qt en modo offscreen (QT_QPA_PLATFORM=offscreen); esperas con qtbot.waitSignal, nunca con sleep.
#
# Placeholders: {US_ID}, {slug}, {FEATURE_TITLE}, {MAIN_WINDOW_CLASS} (vista principal del MVC).

"""Step definitions para {FEATURE_TITLE} ({US_ID})."""

import pytest
from PyQt6.QtCore import Qt
from pytest_bdd import scenarios, given, when, then, parsers

# Enlaza TODOS los escenarios del feature; no usar un @scenario por escenario.
scenarios("../features/{US_ID}-{slug}.feature")


@pytest.fixture
def app_window(qtbot):
    """Ventana principal real, registrada en qtbot."""
    window = {MAIN_WINDOW_CLASS}()
    qtbot.addWidget(window)
    window.show()
    return window


@given("que la aplicación está iniciada")
def aplicacion_iniciada(app_window):
    assert app_window.isVisible()


@given(parsers.parse('que "{widget}" muestra "{valor}"'))
def widget_muestra_valor_inicial(app_window, widget, valor):
    assert getattr(app_window, widget).text() == valor


@when(parsers.parse('el usuario escribe "{texto}" en "{widget}"'))
def usuario_escribe(app_window, qtbot, widget, texto):
    campo = getattr(app_window, widget)
    campo.clear()
    qtbot.keyClicks(campo, texto)


@when(parsers.parse('el usuario hace click en "{widget}"'))
def usuario_hace_click(app_window, qtbot, widget):
    qtbot.mouseClick(getattr(app_window, widget), Qt.MouseButton.LeftButton)


@then(parsers.parse('se muestra "{valor}" en "{widget}"'))
def widget_muestra_valor(app_window, widget, valor):
    assert getattr(app_window, widget).text() == valor
