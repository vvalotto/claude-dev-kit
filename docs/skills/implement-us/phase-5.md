# Fase 5: Tests de Integración

**Qué aprobás:** Los tests de integración.

## Qué hace

- Obtiene las **aristas de dependencia** entre los componentes del plan (`--edges`).
- Diseña un caso de integración por arista: lo que el llamador supone del colaborador es lo que éste hace realmente.
- Escribe y ejecuta los tests, y comprueba con `--edges --check` que cada arista quedó cubierta.

## Qué produce

- `tests/integration/…`
- `docs/plans/{US_ID}-test-design.md` (sección `## Integración`)

## Si falla

Una arista sin test hace fallar la comprobación; el protocolo de recuperación está en la fase.

---

> **Fuente de verdad:** [`skills/implement-us/phases/phase-5-integration-tests.md`](../../../skills/implement-us/phases/phase-5-integration-tests.md). Esta página es un resumen para el usuario; el detalle de cada paso está ahí. Las rutas de los artefactos están en [`artifacts.md`](../../../skills/implement-us/artifacts.md).

[← Fase 4](phase-4.md) · [Índice del skill](index.md) · [Fase 6 →](phase-6.md)
