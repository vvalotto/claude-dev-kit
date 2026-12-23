# Fase 6: Validación BDD

**Qué aprobás:** Los escenarios ejecutados y las verificaciones manuales.

## Qué hace

- Implementa los steps de los escenarios aprobados en la Fase 1 (`scenarios()` de pytest-bdd).
- Los ejecuta generando un JUnit y **cruza el feature con los resultados** (`--bdd-results`): todos los escenarios deben ejecutarse y pasar.
- Lista las verificaciones manuales (criterios de JavaScript) para que las confirmes.

## Qué produce

- `tests/step_defs/test_{slug}_steps.py`
- `reports/bdd-results.xml` (transitorio)

## Si falla

Un escenario que no se ejecuta o falla se diagnostica; si el problema está en el feature o el plan, se vuelve a esa fase.

---

> **Fuente de verdad:** [`skills/implement-us/phases/phase-6-bdd-validation.md`](../../../skills/implement-us/phases/phase-6-bdd-validation.md). Esta página es un resumen para el usuario; el detalle de cada paso está ahí. Las rutas de los artefactos están en [`artifacts.md`](../../../skills/implement-us/artifacts.md).

[← Fase 5](phase-5.md) · [Índice del skill](index.md) · [Fase 7 →](phase-7.md)
