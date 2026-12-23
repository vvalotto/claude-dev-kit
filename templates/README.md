# Templates — documentación técnica

Plantillas que `/implement-us` usa como **estructura de referencia** al generar artefactos. Arquitectura del sistema: [docs/developer/architecture/template-system.md](../docs/developer/architecture/template-system.md).

Un template no lo rellena un motor: lo lee el agente de la fase y lo completa con los datos de la US (contexto, plan, perfil). La excepción es el reporte final, cuyos hechos genera `validate-setup.py --report`.

---

## Templates

| Fase | Template | Genera | Quién lo completa |
|------|----------|--------|-------------------|
| 1 | `bdd/scenario.feature` (o el de `bdd_config.feature_template` del perfil) | `tests/features/{US_ID}-{slug}.feature` | Agente |
| 2 | `planning/implementation-plan.md` | `docs/plans/{US_ID}-plan.md` | Agente |
| 3 y 4 | `testing/test-unit.py.tpl` | `tests/unit/…` | Agente |
| 5 | `testing/test-integration.py.tpl` | `tests/integration/…` | Agente |
| 6 | `bdd/steps.py` (o `bdd_config.steps_template`) | `tests/step_defs/test_{slug}_steps.py` | Agente |
| 9 | `reporting/implementation-report.md` | `docs/reports/{US_ID}-report.md` | Script (hechos) y agente (4 secciones `<!-- AGENTE -->`) |

Perfiles con template BDD propio: `pyqt-mvc` (`bdd/pyqt-scenario.feature`, `bdd/pyqt-steps.py`) y `fastapi-rest` (`bdd/api-scenario.feature`, `bdd/api-steps.py`). El resto usa los genéricos de `config.json`.

---

## Variables

Placeholders `{VARIABLE}` en mayúsculas. Los valores salen de `docs/plans/{US_ID}-context.md`, del plan y de la HU:

| Template | Variables |
|----------|-----------|
| `scenario.feature` | `{FEATURE_TITLE}`, `{US_ID}`, `{USER_ROLE}`, `{USER_WANT}`, `{USER_BENEFIT}`, `{BACKGROUND_SETUP}`, `{SCENARIO_N_NAME}`, `{PRECONDITION}`, `{ACTION}`, `{EXPECTED_RESULT}` |
| `implementation-plan.md` | `{US_ID}`, `{US_TITLE}`, `{US_POINTS}`, `{US_PRIORITY}`, `{PROFILE}`, `{ARCHITECTURE_PATTERN}`, `{USER_ROLE}`, `{USER_WANT}`, `{USER_BENEFIT}` |
| `test-unit.py.tpl` | `{COMPONENT_NAME}`, `{N}`, `{US_ID}`, `{MODULE_PATH}`, `{CLASS_NAME}`, `{Metodo}` |
| `test-integration.py.tpl` | `{US_ID}`, `{ORIGEN}`, `{DESTINO}`, `{MODULE_PATH_ORIGEN}`, `{MODULE_PATH_DESTINO}`, `{CLASE_ORIGEN}`, `{CLASE_DESTINO}`, `{Operacion}` |
| `steps.py` | `{US_ID}`, `{slug}`, `{FEATURE_TITLE}`, `{PUNTO_DE_ENTRADA}` |
| `implementation-report.md` | `{US_ID}`, `{US_TITLE}`, `{PROFILE}`, `{PRIORITY}`, `{POINTS}`, `{REPORT_DATE}`, `{CRITERIA}`, `{COMPONENTS}`, `{TESTS}`, `{QUALITY}`, `{TIMES}`, `{ACTIVE_TIME}` |

Los placeholders en minúscula (`{motivo}`, `{ruta}`, `{tipo}`, `{nombre}`) son marcas de llenado del agente, no variables del perfil.

---

## Snippets

Bloques por perfil, definidos en la clave `snippets` de `customizations/{perfil}.json`:

| Snippet | Se usa en | Qué es |
|---------|-----------|--------|
| `integration_checklist` | Fase 2 (guía de la tarea de integración del plan) | Checklist de integración del stack |
| `test_imports` | `test-unit.py.tpl`, `test-integration.py.tpl` | Imports propios del framework de testing |
| `test_fixtures` | `test-unit.py.tpl` | Fixtures pytest del stack |

En los templates de test, las líneas `{SNIPPET:...}` son **opcionales**: si el perfil no define el snippet, se elimina la línea. Un bloque que no aplica se reemplaza por un comentario `n/a — {motivo}`; no se deja vacío.

---

## Modificar o agregar

- **Template existente:** editalo y verificá que la fase que lo usa sigue describiendo sus placeholders; el reporte tiene tests (`tests/test_validate_setup.py`, clase `TestRunReport`).
- **Variable nueva:** documentala en la tabla de arriba y en la fase que completa el template.
- **Snippet nuevo:** agregalo a `snippets` de los perfiles que lo necesiten, usalo en el template como línea opcional y documentalo acá.
- **Template nuevo:** ubicalo en su categoría, referencialo desde la fase que lo usa y agregalo a la tabla de este README. Para un stack nuevo, no toques los perfiles bundleados: usá `/adapt-project`.

---

**Última actualización:** 2026-12-23 — refactor v2.0.0
