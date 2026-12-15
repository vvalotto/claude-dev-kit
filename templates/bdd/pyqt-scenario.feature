# Template: Escenario BDD (Gherkin) — específico para perfil pyqt-mvc
# Este template se usa como referencia estructural para generar archivos
# .feature de features con interfaz gráfica PyQt6.
#
# Variables disponibles: ver templates/bdd/scenario.feature (genérico).
# Diferencia respecto al genérico: steps orientados a interacción de UI
# (widgets, clicks, valores mostrados) en vez de HTTP/dominio puro.
# Mismas convenciones de idioma, nombres y tags que el genérico.
#
# Step patterns de referencia (ver customizations/pyqt-mvc.json → bdd_config):
# - given_ui: "Given que la aplicación PyQt está iniciada"
# - when_click: "When el usuario hace click en {widget}"
# - then_display: "Then se muestra {value} en {widget}"

Feature: {FEATURE_TITLE} ({US_ID})
  Como {USER_ROLE}
  Quiero {USER_WANT}
  Para {USER_BENEFIT}

  Background:
    Given que la aplicación PyQt está iniciada
    And la configuración está cargada

  Scenario: AC1 — {SCENARIO_1_NAME}
    Given que {widget_inicial} muestra "{VALOR_INICIAL}"
    When el usuario hace click en "{WIDGET_1}"
    And el usuario hace click en "{WIDGET_2}"
    Then se muestra "{VALOR_ESPERADO}" en "{widget_resultado}"

  Scenario: AC2 — {SCENARIO_2_NAME}
    Given que {PRECONDICION}
    When el usuario hace click en "{WIDGET}"
    Then se muestra "{VALOR_ESPERADO}" en "{widget_resultado}"

  # Agregar más escenarios según criterios de aceptación

# Notas de implementación:
# - Al menos un escenario por cada criterio de aceptación (más uno por cada error/límite)
# - Given: estado inicial de la UI (valores en pantalla, configuración cargada)
# - When: interacción del usuario (click, tipeo, selección)
# - Then: valor observable en un widget concreto
# - Usar nombres de widget consistentes con los definidos en la vista (MVC)
