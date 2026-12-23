# Fase 7: Quality Gates

**Qué aprobás:** El resultado de calidad.

## Qué hace

- Mide **solo los archivos de producción del plan**, no todo el proyecto.
- Usa **CodeGuard** si está activo en el contexto; si no, `pylint` y `radon`.
- Los umbrales salen de `pyproject.toml`. Una métrica solo se exceptúa con `[aceptar excepción {métrica}: {motivo}]`, dicho por vos.
- Presenta el resultado (`APROBADO` o `RECHAZADO`) con los hallazgos.

## Qué produce

- `quality/reports/{US_ID}-quality.json`

## Si falla

Un rechazo se diagnostica y se corrige en la fase que corresponda (código, tests); el umbral no se baja.

---

> **Fuente de verdad:** [`skills/implement-us/phases/phase-7-quality-gates.md`](../../../skills/implement-us/phases/phase-7-quality-gates.md). Esta página es un resumen para el usuario; el detalle de cada paso está ahí. Las rutas de los artefactos están en [`artifacts.md`](../../../skills/implement-us/artifacts.md).

[← Fase 6](phase-6.md) · [Índice del skill](index.md) · [Fase 8 →](phase-8.md)
