# Plan de Implementación: US-002 - API de Tareas (TODO)

> Reescrito el 2026-12-24, cuando el ejemplo se alineó con la guía de su perfil. Usa el formato vigente de `/implement-us`.

## Información de la Historia

**US:** US-002  
**Título:** API de Tareas (TODO)  
**Prioridad:** Media  
**Puntos:** 3  
**Perfil:** fastapi-rest  
**Patrón:** Capas: Router → Service → Repository

## Resumen

**Como** desarrollador frontend  
**Quiero** una API REST para gestionar tareas  
**Para** construir una aplicación TODO completa

## Trazabilidad

| Criterio | Descripción | Tareas |
|---|---|---|
| AC1 | `GET /api/v1/tasks` lista las tareas, por páginas | T1, T3, T4, T5 |
| AC2 | `GET /api/v1/tasks/{id}` devuelve una tarea, o 404 | T3, T4, T5, T6 |
| AC3 | `POST /api/v1/tasks` crea una tarea | T1, T2, T3, T4, T5 |
| AC4 | `PUT /api/v1/tasks/{id}` reemplaza una tarea, o 404 | T1, T3, T4, T5, T6 |
| AC5 | `DELETE /api/v1/tasks/{id}` elimina una tarea, o 404 | T3, T4, T5, T6 |
| AC6 | Los datos inválidos se rechazan con 422 y un detalle por campo | T1, T5 |
| AC7 | La documentación interactiva está en `/docs` | T6 |

## Tareas

- [x] T1 — Schemas (schema)
  - `app/api/tasks/schemas.py`: lo que la API recibe y devuelve
  - Contrato:
    - `TaskCreate(title: str, description: str | None)` — `title` de 1 a 200 caracteres, `description` hasta 1000
    - `TaskUpdate(title: str, description: str | None, completed: bool)`
    - `TaskResponse`, `TaskPage(items, total, skip, limit)`
  - Cubre: AC1, AC3, AC4, AC6
- [x] T2 — Modelo y migración (modelo)
  - `app/api/tasks/models.py`: tabla `tasks`
  - `app/db/migrations/versions/0001_create_tasks.py`: crea la tabla
  - Contrato: ninguno — solo declara columnas
  - Cubre: AC3
- [x] T3 — TaskRepository (repositorio)
  - `app/api/tasks/repository.py`: consultas; nunca hace commit
  - Contrato:
    - `TaskRepository.add(task: Task) -> Task`
    - `TaskRepository.get(task_id: int) -> Task | None`
    - `TaskRepository.list_page(skip: int, limit: int) -> list[Task]` — ordenadas por ID
    - `TaskRepository.count() -> int`
    - `TaskRepository.update(task: Task, **values: object) -> Task`
    - `TaskRepository.delete(task: Task) -> None`
  - Cubre: AC1, AC2, AC3, AC4, AC5
- [x] T4 — TaskService (servicio)
  - `app/api/tasks/service.py`: casos de uso, sin HTTP
  - `app/api/tasks/exceptions.py`: `TaskNotFoundError`
  - Contrato:
    - `TaskService.create_task(data: TaskCreate) -> TaskResponse`
    - `TaskService.list_tasks(skip: int, limit: int) -> TaskPage`
    - `TaskService.get_task(task_id: int) -> TaskResponse` — `TaskNotFoundError`
    - `TaskService.update_task(task_id: int, data: TaskUpdate) -> TaskResponse` — `TaskNotFoundError`
    - `TaskService.delete_task(task_id: int) -> None` — `TaskNotFoundError`
  - Cubre: AC1, AC2, AC3, AC4, AC5
- [x] T5 — Router y dependencias (router)
  - `app/api/tasks/router.py`: endpoints; un llamado al servicio cada uno
  - `app/api/tasks/dependencies.py`: `get_db` → repositorio → servicio
  - Contrato:
    - `GET ""`, `GET "/{task_id}"`, `POST ""` (201), `PUT "/{task_id}"`, `DELETE "/{task_id}"` (204)
  - Cubre: AC1, AC2, AC3, AC4, AC5, AC6
- [x] T6 — Aplicación (cableado)
  - `app/main.py`: aplicación y prefijo `/api/v1`
  - `app/core/exception_handlers.py`: `TaskNotFoundError` → 404
  - `app/db/session.py`: una sesión y una transacción por request
  - Contrato: ninguno — solo cableado
  - Cubre: AC2, AC4, AC5, AC7

## Dependencias e integración

| Elemento | ¿Existe? | Acción |
|---|---|---|
| Base de datos (`app/db/`) | no | crear, con SQLite y migraciones de Alembic |

**Historias bloqueantes:** ninguna  
**Librerías nuevas:** `sqlalchemy[asyncio]`, `aiosqlite`, `alembic`
