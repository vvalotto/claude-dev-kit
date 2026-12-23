# Fase 1: Generación de Escenarios BDD

**Qué aprobás:** Los escenarios Gherkin.

## Qué hace

- Traduce cada criterio de aceptación en escenarios Given-When-Then.
- Guarda el `.feature` y lo valida con `--feature` (todos los criterios cubiertos).
- Los criterios que solo se pueden comprobar en el navegador (JavaScript) van a `## Verificación manual` del diseño de tests, no a un escenario ejecutable.
- Te presenta los escenarios y espera tu respuesta.

## Qué produce

- `tests/features/{US_ID}-{slug}.feature`
- `docs/plans/{US_ID}-test-design.md` (sección `## Verificación manual`)

## Si falla

Si `--feature` encuentra criterios sin escenario, los agrega antes de pedirte aprobación.

---

> **Fuente de verdad:** [`skills/implement-us/phases/phase-1-bdd.md`](../../../skills/implement-us/phases/phase-1-bdd.md). Esta página es un resumen para el usuario; el detalle de cada paso está ahí. Las rutas de los artefactos están en [`artifacts.md`](../../../skills/implement-us/artifacts.md).

[← Fase 0](phase-0.md) · [Índice del skill](index.md) · [Fase 2 →](phase-2.md)
