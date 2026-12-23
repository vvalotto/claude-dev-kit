# Fase 4: Tests Unitarios

**Qué aprobás:** Los tests de caja blanca.

## Qué hace

- Mide la cobertura de **ramas** del código ya implementado.
- Diseña y escribe los casos de caja blanca (ramas, excepciones) que faltan; los de caja negra ya existen de la Fase 3.
- Un test unitario prueba una unidad de forma aislada: toda colaboración externa se reemplaza por un doble.
- Ejecuta y cierra la cobertura contra el umbral del proyecto.

## Qué produce

- `tests/unit/…` completo

## Si falla

Un test que falla se diagnostica contra el código o el contrato; no se relaja el test para que pase.

---

> **Fuente de verdad:** [`skills/implement-us/phases/phase-4-unit-tests.md`](../../../skills/implement-us/phases/phase-4-unit-tests.md). Esta página es un resumen para el usuario; el detalle de cada paso está ahí. Las rutas de los artefactos están en [`artifacts.md`](../../../skills/implement-us/artifacts.md).

[← Fase 3](phase-3.md) · [Índice del skill](index.md) · [Fase 5 →](phase-5.md)
