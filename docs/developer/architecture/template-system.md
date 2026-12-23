# Sistema de Templates — documentación técnica

Cómo `/implement-us` usa las plantillas de `templates/`. Catálogo, variables y snippets: [templates/README.md](../../../templates/README.md).

---

## Principio

Un template es una **estructura de referencia**, no un archivo a rellenar por un motor de reemplazo. Cada fase indica qué template usa, y el agente lo completa con los datos de la US. Lo que se puede generar sin criterio se genera con script: los hechos del reporte final salen de `validate-setup.py --report`, y el agente solo completa las cuatro secciones marcadas `<!-- AGENTE -->`.

## Fuentes de los valores

| Dato | Fuente |
|------|--------|
| US (`{US_ID}`, `{US_TITLE}`, puntos, prioridad), perfil, patrón de arquitectura | `docs/plans/{US_ID}-context.md` |
| Componentes, tareas, rutas | `docs/plans/{US_ID}-plan.md` |
| Rutas de templates BDD, marcadores, snippets | `customizations/{perfil}.json` (`bdd_config`, `test_framework_config`, `snippets`) |
| Resultados, calidad, tiempos | JUnit, `quality.json`, tracking (los lee `--report`) |

Los umbrales de calidad **no** pasan por templates: viven en el `pyproject.toml` del proyecto.

## Snippets

Un snippet es un bloque de texto o código por perfil en la clave `snippets` del perfil. En los templates de test aparece como línea `{SNIPPET:id}`, **opcional**: si el perfil no lo define, se elimina la línea. Los snippets vigentes son `integration_checklist`, `test_imports` y `test_fixtures`. Los snippets que ningún template ni fase lee se eliminan; no se dejan "por si acaso".

## Templates BDD por perfil

`config.json` define `bdd_config.feature_template` y `steps_template` genéricos. Un perfil puede sobrescribirlos (`pyqt-mvc` y `fastapi-rest` lo hacen). Las Fases 1 y 6 leen esas claves y usan el template como referencia estructural, sin copiarlo literal.

## Extensibilidad

1. **Template nuevo:** crearlo en `templates/{categoría}/`, referenciarlo desde la fase que lo usa y documentarlo en `templates/README.md`.
2. **Variable nueva:** documentarla en el catálogo y en la fase que completa el template.
3. **Snippet nuevo:** agregarlo a los perfiles que lo necesiten, con su uso explícito en un template o en una fase.
4. **Stack nuevo:** `/adapt-project` genera un perfil custom y su guía a partir del perfil más cercano; los bundleados no se editan.

## Buenas prácticas

- Un template no repite reglas que ya viven en el perfil o en su guía de diseño.
- No hay estimaciones de tiempo en ningún template (el tracking registra solo tiempos reales).
- Lo que un script puede producir o verificar no queda a cargo del agente.
- Un campo que no aplica se completa con `n/a — {motivo}`, no se deja vacío ni se borra la sección.

---

**Última actualización:** 2026-12-23 — refactor v2.0.0
