# Guía de diseño: fastapi-rest

**Perfil:** `customizations/fastapi-rest.json` · **Patrón:** arquitectura en capas por feature (`router → service → repository → models`), async, FastAPI + SQLAlchemy 2.0 + Pydantic v2

> Reglas cortas y verificables. El perfil dice **qué archivos se crean** (`component_structure`) y las convenciones HTTP (`api_conventions`); esta guía dice **cómo se relacionan**. Si el `architecture_doc` del proyecto contradice una regla, manda el documento del proyecto.

## Dependencias permitidas

| Componente | Puede importar | No puede importar |
|---|---|---|
| Router | `fastapi`, schemas, service (por `Depends`), `exceptions` del feature | repository, models ORM, `AsyncSession` directo |
| Service | schemas (para tipar), repository, `exceptions` del feature | `fastapi` (`HTTPException`, `Request`, `status`) |
| Repository | models ORM, `sqlalchemy`, `AsyncSession` | `fastapi`, schemas de request/response |
| Schemas | `pydantic` | models ORM, service, repository |
| Models ORM | `sqlalchemy` | `fastapi`, schemas, service |

## Reglas

1. **El router es delgado.** Valida con schemas, recibe el service con `Depends`, delega y responde con `response_model`. Sin lógica de negocio ni acceso a datos.
2. **El service contiene las reglas de negocio** y no importa `fastapi`. Ante un error lanza una excepción del feature, nunca `HTTPException`.
3. **El repository es solo acceso a datos.** Sin reglas de negocio. Recibe una `AsyncSession` por inyección.
4. **La transacción la gestiona la dependencia de sesión (`get_db`) o el service, nunca el repository.** Una operación con varios repositories es atómica; el repository solo hace `flush`.
5. **Schemas en Pydantic v2:** `model_config = ConfigDict(from_attributes=True)` y `field_validator`. Los nombres son `{Feature}Create`, `{Feature}Update`, `{Feature}Response` y `{Feature}InDB`.
6. **Nunca se devuelve un model ORM:** la respuesta siempre es un schema `Response`.
7. **Async de punta a punta.** Endpoint, service y repository son `async`; nada bloqueante dentro de un endpoint `async`.
8. **Cadena de inyección en `dependencies.py` del feature:** `get_db → get_{feature}_repository → get_{feature}_service`. El service no instancia repositories.
9. **Las excepciones del feature viven en `exceptions.py`** y se traducen a HTTP en `app/core/exception_handlers.py`, registrado en la app.
10. **Status codes, paginación y filtros según `api_conventions`:** 201 en POST, 204 en DELETE, 404, 422, y `skip/limit` con sus topes.
11. **Todo cambio en models lleva una migración Alembic** en `app/db/migrations/`.
12. **Rutas protegidas con `Depends(get_current_user)`.** El router se registra con prefijo `/api/v1/` y `tags`.

## Clases base

El perfil no exige `BaseService` ni `BaseRepository`. Si el proyecto las define (buscar `class BaseRepository` en el código), usalas e importalas desde donde estén definidas. Si no existen, usá clases planas. No inventes rutas de importación.

## Anti-patrones

- `raise HTTPException(...)` dentro de un service o un repository.
- Devolver un model ORM o un `dict` suelto desde un endpoint.
- Un `Session` síncrono en un repository `async`.
- `from pydantic import validator` (es Pydantic v1) o `class Config:` dentro de un schema.
- Instanciar un repository o abrir una sesión dentro del service.
- Un `commit()` dentro de un repository.
- Un model nuevo sin su migración.

## Cómo verificar

Cada comando debe dar vacío (`{feature}` es el nombre del feature):

```bash
# Regla 2: el service no importa fastapi
grep -nE "^(from|import) fastapi|HTTPException" app/api/{feature}/service.py
# Regla 1 y 3: el router no toca repositories ni models
grep -nE "^(from|import) .*(repository|models)" app/api/{feature}/router.py
# Regla 3: el repository no importa fastapi ni schemas
grep -nE "^(from|import) (fastapi|.*schemas)" app/api/{feature}/repository.py
# Regla 4: el repository no hace commit
grep -n "commit()" app/api/{feature}/repository.py
# Regla 5: nada de Pydantic v1
grep -rnE "import validator|class Config:" app/api/{feature}/
```
