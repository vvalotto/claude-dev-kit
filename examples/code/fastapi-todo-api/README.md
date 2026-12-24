# API de Tareas (TODO)

Una API REST para gestionar tareas, hecha con FastAPI y SQLAlchemy asíncrono. Guarda los datos en SQLite y maneja el esquema con migraciones de Alembic.

Es el proyecto de ejemplo del perfil `fastapi-rest` de [Claude Dev Kit](../../../README.md).

## Qué hace

| Método | Ruta | Qué hace | Respuesta |
|---|---|---|---|
| GET | `/api/v1/tasks?skip=0&limit=100` | Lista las tareas, por páginas | 200 |
| GET | `/api/v1/tasks/{id}` | Devuelve una tarea | 200, 404 |
| POST | `/api/v1/tasks` | Crea una tarea | 201, 422 |
| PUT | `/api/v1/tasks/{id}` | Reemplaza una tarea: lo que no se envía vuelve a su valor por defecto | 200, 404, 422 |
| DELETE | `/api/v1/tasks/{id}` | Elimina una tarea | 204, 404 |

## Instalación

Requiere Python 3.10 o superior.

```bash
cd examples/code/fastapi-todo-api
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Uso

Creá la base de datos y levantá la API:

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

En otra terminal:

```bash
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Comprar leche"}'
# {"id":1,"title":"Comprar leche","description":null,"completed":false}

curl http://localhost:8000/api/v1/tasks
# {"items":[{"id":1,...}],"total":1,"skip":0,"limit":100}
```

La documentación interactiva está en <http://localhost:8000/docs>. Para usar otra base, definí `DATABASE_URL` (por defecto, `sqlite+aiosqlite:///./todo.db`).

## Estructura

```
app/
├── main.py                    # aplicación y prefijo /api/v1
├── api/tasks/                 # todo lo de tareas, junto
│   ├── router.py              # HTTP: un llamado al servicio por endpoint
│   ├── service.py             # casos de uso, sin HTTP
│   ├── repository.py          # consultas, sin commit
│   ├── models.py              # tabla tasks (SQLAlchemy)
│   ├── schemas.py             # lo que entra y sale (Pydantic)
│   ├── dependencies.py        # sesión → repositorio → servicio
│   └── exceptions.py          # TaskNotFoundError
├── core/                      # configuración y excepciones → HTTP
└── db/                        # sesión, base declarativa y migraciones
tests/
├── unit/tasks/                # servicio (con doble del repositorio) y schemas
├── integration/               # API, repositorio y migraciones, con SQLite real
├── features/                  # escenarios Gherkin
└── step_defs/
```

La dependencia va en un solo sentido: `router` → `service` → `repository`. El servicio no sabe que existe HTTP: si una tarea no está, lanza `TaskNotFoundError`, y `core/exception_handlers.py` la convierte en un 404. El repositorio nunca hace `commit`: la transacción es de `get_db`, una por request.

## Tests

```bash
pytest                      # todos: 49
pytest tests/unit           # unitarios: 18
pytest tests/integration    # integración: 25
pytest tests/step_defs      # BDD: 6
```

## Calidad

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 9.79 | ≥ 8.0 |
| Cobertura, con ramas | 100 % | ≥ 90 % |
| Complejidad ciclomática máxima | 2 | ≤ 10 |
| Índice de mantenibilidad mínimo | 56.6 | ≥ 20 |

Cómo se midió: [VALIDATION-REPORT.md](VALIDATION-REPORT.md).

## Documentos

- [Historia de usuario](historias-usuario/US-002.md)
- [Plan de implementación](docs/planning/US-002-plan.md)
- [Reporte de validación](VALIDATION-REPORT.md)
- [Tutorial](../../../docs/examples/fastapi-project.md)
- [Guía de diseño del perfil](../../../skills/implement-us/guides/fastapi-rest.md)
