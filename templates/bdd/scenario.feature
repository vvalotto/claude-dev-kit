# Template: Escenario BDD (Gherkin)
# Referencia estructural para generar archivos .feature (ver phases/phase-1-bdd.md).
#
# Convenciones:
# - Keywords en inglés (Feature, Scenario, Given, When, Then, And) y texto en español.
# - NO usar `# language:` ni keywords en español: con pytest-bdd el escenario
#   pasaría en verde sin ejecutar ningún paso.
# - Sin tags (@US-...): pytest-bdd los convierte en marks.
# - Cada escenario se nombra "ACn — comportamiento", donde ACn es el criterio
#   de aceptación de la HU que verifica.
#
# Variables disponibles:
# - {FEATURE_TITLE}: Título de la feature
# - {US_ID}: ID de historia de usuario (ej. US-001)
# - {USER_ROLE}: Rol del usuario (ej. "un usuario", "un administrador")
# - {USER_WANT}: Acción que quiere realizar
# - {USER_BENEFIT}: Beneficio esperado
# - {BACKGROUND_SETUP}: Steps de setup inicial (específico del perfil)
# - {SCENARIO_N_NAME}: Nombre del escenario N
# - {PRECONDITION_N}: Precondición N
# - {ACTION}: Acción principal del escenario
# - {EXPECTED_RESULT_N}: Resultado esperado N

Feature: {FEATURE_TITLE} ({US_ID})
  Como {USER_ROLE}
  Quiero {USER_WANT}
  Para {USER_BENEFIT}

  Background:
{BACKGROUND_SETUP}

  Scenario: AC1 — {SCENARIO_1_NAME}
    Given {PRECONDITION_1}
    And {PRECONDITION_2}
    When {ACTION}
    Then {EXPECTED_RESULT_1}
    And {EXPECTED_RESULT_2}

  Scenario: AC2 — {SCENARIO_2_NAME}
    Given {PRECONDITION}
    When {ACTION}
    Then {EXPECTED_RESULT}

  # Agregar más escenarios según criterios de aceptación

# Notas de implementación:
# - Al menos un escenario por cada criterio de aceptación (más uno por cada error/límite)
# - Given: Estado inicial/precondiciones
# - When: Acción del usuario o evento del sistema
# - Then: Resultado observable esperado
# - And/But: Para múltiples condiciones
