# Reporte de Validación — Reservas API (hexagonal-ddd-bc)

**Fecha:** 2026-12-24

## Comandos ejecutados

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python -m pytest
PYTHONPATH=src python -m pylint src/reservas/domain src/reservas/application
python -m radon cc src/reservas -a
```

## Resultados

### Tests

```
43 passed
```

- Unitarios: `tests/unit/reservas/` (29 tests — ValueObjects, AggregateRoot, ambos Handlers)
- Integración: `tests/integration/reservas/` (9 tests — Repository real + API end-to-end)
- BDD: `tests/step_defs/test_reserva_de_un_recurso_steps.py` (5 escenarios — camino feliz, solapamiento, fecha pasada, 404)

### Coverage

Scope del perfil (`domain/` + `application/`): **100%** (umbral: 90%)

### Pylint

Scope del perfil (`domain/` + `application/`): **9.41/10** (umbral: 8.0)

Hallazgos no bloqueantes (por debajo del umbral, no requieren corrección):
- `too-many-arguments` en el constructor y en `crear()` de `Reserva` (6 parámetros — razonable
  para un aggregate con esta cantidad de atributos de dominio)
- `too-few-public-methods` en ambos Handlers y en `PublicadorEventos` (esperado: el patrón
  Command/QueryHandler expone intencionalmente un solo método `handle()`)
- `duplicate-code` entre `CrearReservaComando` y `ReservaDTO` (ambos son
  dataclasses con campos similares — duplicación aceptable entre un comando
  de entrada y un DTO de salida, son conceptos distintos)

### Complejidad Ciclomática

Todas las funciones/métodos calificados **A** (máximo observado: 4).
Umbral del perfil: ≤ 10 por función.

### Reglas de dependencia

Los controles de `skills/implement-us/guides/hexagonal-ddd-bc.md` (sección
"Cómo verificar") dan vacío: `api/` no importa `domain/` ni `infrastructure/`,
`application/` no importa `infrastructure/` ni `api/`, y `domain/` no importa
otras capas ni frameworks.

## Estado Final

**✅ APROBADO** — el BC `reservas` cumple todos los quality gates del perfil
`hexagonal-ddd-bc`.
