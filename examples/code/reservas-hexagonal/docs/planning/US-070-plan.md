# US-070: Reserva de un Recurso — Plan de Implementación

**Stack:** hexagonal-ddd-bc
**Perfil:** hexagonal-ddd-bc.json
**Arquitectura:** Hexagonal DDD BC-First (`domain → application → infrastructure → api`)
**Bounded Context:** `reservas`
**Fecha:** 2026-09-05 (actualizado el 2026-12-24 para cumplir la guía del perfil)

---

## 1. Contexto

La historia de usuario US-070 solicita permitir la reserva de un recurso (ej. una
mesa) en una fecha y horario, evitando solapamientos con otras reservas
confirmadas del mismo recurso. El perfil `hexagonal-ddd-bc` indica:

- Arquitectura hexagonal con DDD, organizada por Bounded Context
- `domain/` sin dependencias externas — solo puede importar de su propio `domain/`
- Orden de implementación obligatorio: ValueObjects → DomainEvents → AggregateRoot
  → Ports → CommandHandlers → QueryHandlers → Repositories → ApiRouter → Bootstrap
- Quality Gates: Pylint ≥ 8.0, Coverage ≥ 90% (scope: `domain/` + `application/`),
  CC ≤ 10 por función

## 2. Arquitectura Seleccionada

```
src/bootstrap.py                         ← Cableado: crear_app()
src/reservas/
├── domain/
│   ├── aggregates/reserva.py            ← AggregateRoot Reserva
│   ├── value_objects/
│   │   ├── fecha_reserva.py             ← ValueObject FechaReserva
│   │   └── rango_horario.py             ← ValueObject RangoHorario
│   ├── events/reserva_creada.py         ← DomainEvent ReservaCreada
│   ├── ports/reserva_repository.py      ← Port ReservaRepository
│   ├── ports/publicador_eventos.py      ← Port PublicadorEventos
│   └── errors.py                        ← Excepciones de dominio
├── application/
│   ├── commands/crear_reserva_handler.py    ← CommandHandler
│   └── queries/obtener_reserva_handler.py   ← QueryHandler
├── infrastructure/
│   ├── repositories/reserva_repository_memoria.py  ← Repository (en memoria)
│   └── events/publicador_eventos_log.py            ← Publicador (en el log)
└── api/
    └── router.py                        ← ApiRouter (FastAPI)
```

## 3. Tareas (en orden de implementación obligatorio)

- [x] **ValueObjects:** `FechaReserva` (se compara con el día que le pasan) y `RangoHorario`
      (rechaza horarios invertidos/vacíos, expone `se_solapa_con`)
- [x] **DomainEvent:** `ReservaCreada` (inmutable, registra qué/cuándo)
- [x] **AggregateRoot:** `Reserva` — factory `crear()` que valida invariantes
      (entre ellas, que la fecha no haya pasado; recibe id y hora) y emite `ReservaCreada`; método `cancelar()`; método `se_solapa_con()`
- [x] **Ports:** `ReservaRepository` (ABC) — `guardar`, `obtener_por_id`,
      `existe_solapamiento`; `PublicadorEventos` (ABC) — `publicar`
- [x] **CommandHandler:** `CrearReservaHandler` — verifica solapamiento vía
      repositorio, delega la creación al aggregate, persiste y publica los eventos
- [x] **QueryHandler:** `ObtenerReservaHandler` — lee del repositorio, traduce a
      `ReservaDTO` (sin exponer el aggregate)
- [x] **Repository:** `ReservaRepositoryMemoria` — implementación en memoria del
      Port, para el tutorial y los tests; `PublicadorEventosLog`
- [x] **ApiRouter:** `POST /reservas/` y `GET /reservas/{id}` — solo importa
      `application/`, traduce HTTP ↔ Command/Query
- [x] **Bootstrap:** `src/bootstrap.py` — `crear_app()` elige las
      implementaciones y arma los handlers

## 4. Estrategia de Testing

- **Unitarios** (`tests/unit/reservas/`): ValueObjects, AggregateRoot, ambos
  Handlers — con dobles de los puertos, reloj e id fijos.
- **Integración** (`tests/integration/reservas/`): Repository real +
  Aggregate real; API end-to-end vía `TestClient` con una app nueva por test
  (`crear_app(reloj=...)`).
- **BDD** (`tests/features/US-070-reserva-de-un-recurso.feature` +
  `tests/step_defs/test_reserva_de_un_recurso_steps.py`):
  5 escenarios cubriendo el camino feliz, el rechazo por solapamiento, la
  independencia entre recursos/horarios, la validación de fecha pasada y el 404.

## 5. Quality Gates Esperados

| Métrica | Umbral del perfil | Resultado |
|---|---|---|
| Pylint (`domain/` + `application/`) | ≥ 8.0 | 9.41/10 |
| Coverage (`domain/` + `application/`) | ≥ 90% | 100% |
| Complejidad ciclomática máx. por función | ≤ 10 | A (máx. 4) en todo el BC |
