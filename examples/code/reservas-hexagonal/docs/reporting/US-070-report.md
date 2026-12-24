# US-070: Reserva de un Recurso — Reporte Final

**Perfil:** hexagonal-ddd-bc
**Bounded Context:** `reservas`
**Fecha:** 2026-09-05 (actualizado el 2026-12-24 para cumplir la guía del perfil)

---

## Resumen

Se implementó el BC `reservas` completo siguiendo el perfil `hexagonal-ddd-bc`:
1 AggregateRoot, 2 ValueObjects, 1 DomainEvent, 2 Ports, 1 CommandHandler,
1 QueryHandler, 1 Repository, 1 publicador de eventos, 1 ApiRouter y
`bootstrap.py`, respetando el orden de
implementación y la regla de dependencia (`domain/` no importa nada fuera de
su propio `domain/`).

## Tareas Completadas

Ver checklist completo en [`US-070-plan.md`](../planning/US-070-plan.md) — las
tareas del orden de implementación obligatorio quedaron completas.

## Tests

| Suite | Cantidad | Resultado |
|---|---|---|
| Unitarios (`tests/unit/reservas/`) | 29 | ✅ Todos pasan |
| Integración (`tests/integration/reservas/`) | 9 | ✅ Todos pasan |
| BDD (`tests/features/`) | 5 escenarios | ✅ Todos pasan |
| **Total** | **43** | ✅ |

## Quality Gates

| Métrica | Umbral del perfil | Resultado real | Estado |
|---|---|---|---|
| Pylint (`domain/` + `application/`) | ≥ 8.0 | 9.41/10 | ✅ APROBADO |
| Coverage (`domain/` + `application/`) | ≥ 90% | 100% | ✅ APROBADO |
| Complejidad ciclomática máx. por función | ≤ 10 | A (máx. observado: 4) | ✅ APROBADO |

**Estado final: APROBADO**

## Decisiones Tomadas

- **Repository en memoria** en vez de una base de datos real: mantiene el
  tutorial enfocado en la arquitectura hexagonal (el Port es lo que importa,
  no el motor de persistencia) y evita dependencias externas para correrlo.
- **1 solo DomainEvent** (`ReservaCreada`), sin Event Sourcing: el aggregate
  tiene estado directo (`estado: EstadoReserva`) y el evento es informativo,
  no la fuente de verdad — siguiendo la nota `crud_note` del perfil para BCs
  que no requieren Event Sourcing completo.
- **Invariante de solapamiento resuelta en dos capas**: el ValueObject
  `RangoHorario.se_solapa_con()` resuelve la geometría del solapamiento
  (sin conocer nada de persistencia); el `CommandHandler` orquesta la
  consulta al repositorio y decide si rechazar el comando — así `domain/`
  no depende de infraestructura para su propia lógica de comparación.

- **Cableado solo en `src/bootstrap.py`**: el router no crea repositorios ni
  conoce el dominio; recibe los handlers armados (`crear_router(crear, obtener)`)
  e importa los errores desde `application/`, que los expone como parte del
  contrato de cada caso de uso.
- **Reloj e id inyectados**: que la fecha no haya pasado es una invariante del
  aggregate, pero saber qué día es hoy no. `Reserva.crear()` recibe la hora
  actual y el id; `bootstrap.py` pasa los reales y los tests, valores fijos.

## Próximos Pasos Sugeridos (fuera de alcance de esta HU)

- Cancelación de reservas expuesta vía API (el método `cancelar()` del
  aggregate ya existe pero no tiene endpoint ni CommandHandler propio).
- Persistencia real (ej. SQLAlchemy) implementando el mismo Port
  `ReservaRepository` — el resto del BC no debería cambiar.
