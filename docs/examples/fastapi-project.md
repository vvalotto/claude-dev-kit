# Tutorial: API REST con FastAPI — Tareas

**Perfil:** `fastapi-rest` · **Nivel:** intermedio · **Proyecto terminado:** [`examples/code/fastapi-todo-api/`](../../examples/code/fastapi-todo-api/)

Este tutorial recorre una historia de usuario completa con `/implement-us`. En cada fase ves qué hace el agente, qué te muestra y qué tenés que decidir. Todo el código que aparece está copiado del proyecto terminado: podés abrirlo, correrlo y compararlo con lo que genere tu sesión, que no va a ser idéntico.

## Contenido

1. [Qué vas a construir](#1-qué-vas-a-construir)
2. [Preparar el proyecto](#2-preparar-el-proyecto)
3. [La historia de usuario](#3-la-historia-de-usuario)
4. [Las 10 fases](#4-las-10-fases)
5. [Probarlo](#5-probarlo)
6. [Verificar la arquitectura](#6-verificar-la-arquitectura)
7. [Para seguir](#7-para-seguir)
8. [Recursos](#8-recursos)

---

## 1. Qué vas a construir

Una API REST para gestionar tareas, hecha con FastAPI y SQLAlchemy asíncrono. Guarda los datos en SQLite y maneja el esquema con migraciones de Alembic.

| Método | Ruta | Qué hace | Respuesta |
|---|---|---|---|
| GET | `/api/v1/tasks?skip=0&limit=100` | Lista las tareas, por páginas | 200 |
| GET | `/api/v1/tasks/{id}` | Devuelve una tarea | 200, 404 |
| POST | `/api/v1/tasks` | Crea una tarea | 201, 422 |
| PUT | `/api/v1/tasks/{id}` | Reemplaza una tarea: lo que no se envía vuelve a su valor por defecto | 200, 404, 422 |
| DELETE | `/api/v1/tasks/{id}` | Elimina una tarea | 204, 404 |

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

---

## 2. Preparar el proyecto

Necesitás Python 3.10 o superior, Git y Claude Code.

```bash
mkdir fastapi-todo-api && cd fastapi-todo-api
git init
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

Instalá las dependencias del proyecto y de sus pruebas. La lista está en el [`requirements.txt`](../../examples/code/fastapi-todo-api/requirements.txt) del ejemplo:

```bash
pip install -r requirements.txt
```

Instalá el kit con el perfil `fastapi-rest`:

```bash
git clone https://github.com/vvalotto/claude-dev-kit.git ~/.claude-dev-kit
python ~/.claude-dev-kit/install/installer.py --profile fastapi-rest --yes
```

El instalador crea la carpeta `.claude/` con los skills, las plantillas, el tracking y el perfil activo.

---

## 3. La historia de usuario

El kit no escribe la historia: parte de una ya especificada. Guardala en `historias-usuario/US-002.md` ([versión completa](../../examples/code/fastapi-todo-api/historias-usuario/US-002.md)):

> **Como** desarrollador frontend, **quiero** una API REST para gestionar tareas, **para** construir una aplicación TODO completa.

- **AC1** `GET /api/v1/tasks` lista las tareas, por páginas
- **AC2** `GET /api/v1/tasks/{id}` devuelve una tarea, o 404
- **AC3** `POST /api/v1/tasks` crea una tarea
- **AC4** `PUT /api/v1/tasks/{id}` reemplaza una tarea, o 404
- **AC5** `DELETE /api/v1/tasks/{id}` elimina una tarea, o 404
- **AC6** Los datos inválidos se rechazan con 422 y un detalle por campo
- **AC7** La documentación interactiva está en `/docs`

Los criterios mandan sobre todo lo que sigue. Cada uno tiene que poder comprobarse: si no sabés cómo lo probarías, todavía no está listo.

---

## 4. Las 10 fases

Abrí Claude Code en la carpeta del proyecto y ejecutá:

```bash
/implement-us US-002
```

Al final de cada fase, salvo la 0, el agente te pide una aprobación. Respondés con una de tres palabras: **`aprobar`**, **`ajustar`** con una indicación, o **`rechazar`**. Un "ok" no alcanza para avanzar.

### Fase 0 — Preparación

El agente comprueba que estén las herramientas, lee la historia, detecta el perfil y te pregunta lo que falte, por ejemplo si la historia lleva BDD. Deja el resultado en `docs/plans/US-002-context.md` y empieza a medir el tiempo real.

### Fase 1 — Escenarios BDD

Los criterios se convierten en ejemplos concretos, en `tests/features/`. Este es uno de los 6:

[`tests/features/US-002-task-management.feature`](../../examples/code/fastapi-todo-api/tests/features/US-002-task-management.feature)

```gherkin
  Scenario: Error when getting non-existent task
    When a GET request is sent to "/api/v1/tasks/999"
    Then the response status code is 404
    And the response JSON contains the message "not found"
```

**Qué mirar antes de aprobar:** que el ejemplo use datos reales y que cada resultado se pueda comprobar. ¿Está el caso en que la tarea no existe?

### Fase 2 — Plan

El plan queda en `docs/plans/US-002-plan.md`. Dice *qué* se construye: 6 tareas, cada una con sus archivos, su contrato y los criterios que cubre. Un fragmento:

```markdown
- [ ] T1 — Schemas (schema)
  - `app/api/tasks/schemas.py`: lo que la API recibe y devuelve
  - Contrato:
    - `TaskCreate(title: str, description: str | None)` — `title` de 1 a 200 caracteres, `description` hasta 1000
    - `TaskUpdate(title: str, description: str | None, completed: bool)`
    - `TaskResponse`, `TaskPage(items, total, skip, limit)`
  - Cubre: AC1, AC3, AC4, AC6
- [ ] T4 — TaskService (servicio)
  - `app/api/tasks/service.py`: casos de uso, sin HTTP
  - `app/api/tasks/exceptions.py`: `TaskNotFoundError`
  - Contrato:
    - `TaskService.create_task(data: TaskCreate) -> TaskResponse`
    - `TaskService.list_tasks(skip: int, limit: int) -> TaskPage`
    - `TaskService.get_task(task_id: int) -> TaskResponse` — `TaskNotFoundError`
    - `TaskService.update_task(task_id: int, data: TaskUpdate) -> TaskResponse` — `TaskNotFoundError`
    - `TaskService.delete_task(task_id: int) -> None` — `TaskNotFoundError`
  - Cubre: AC1, AC2, AC3, AC4, AC5
```

**Qué mirar antes de aprobar:** que el contrato diga qué error lanza cada operación. Ahí se decide que el servicio no devuelve `None` ni un código HTTP. El [plan completo](../../examples/code/fastapi-todo-api/docs/planning/US-002-plan.md) está en el ejemplo.

### Fase 3 — Código, con la prueba primero

Por cada tarea, el agente deriva los casos de prueba del contrato, los escribe, los ve fallar y recién entonces programa. Aprobás componente por componente.

El servicio cumple el contrato y nada más. Recibe el repositorio armado, así que se puede probar sin base de datos:

[`app/api/tasks/service.py`](../../examples/code/fastapi-todo-api/app/api/tasks/service.py)

```python
class TaskService:
    ...

    async def get_task(self, task_id: int) -> TaskResponse:
        """Return a task.

        Raises:
            TaskNotFoundError: If the task does not exist.
        """
        return TaskResponse.model_validate(await self._find(task_id))

    async def update_task(self, task_id: int, data: TaskUpdate) -> TaskResponse:
        """Replace the data of a task.

        Raises:
            TaskNotFoundError: If the task does not exist.
        """
        task = await self._repository.update(await self._find(task_id), **data.model_dump())
        return TaskResponse.model_validate(task)

    async def _find(self, task_id: int) -> Task:
        task = await self._repository.get(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)
        return task
```

El router queda delgado. Un llamado al servicio por endpoint, sin `try` ni consultas:

[`app/api/tasks/router.py`](../../examples/code/fastapi-todo-api/app/api/tasks/router.py)

```python
@router.get("/{task_id}", response_model=TaskResponse, summary="Get task by ID")
async def get_task(task_id: int, service: ServiceDep) -> TaskResponse:
    """Return a task, or 404 if it does not exist."""
    return await service.get_task(task_id)


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create task",
)
async def create_task(data: TaskCreate, service: ServiceDep) -> TaskResponse:
    """Create a task."""
    return await service.create_task(data)
```

Las piezas se unen en un solo lugar:

[`app/api/tasks/dependencies.py`](../../examples/code/fastapi-todo-api/app/api/tasks/dependencies.py)

```python
SessionDep = Annotated[AsyncSession, Depends(get_db, scope="function")]


async def get_task_repository(session: SessionDep) -> TaskRepository:
    """Provide the repository with the session of the request."""
    return TaskRepository(session)


async def get_task_service(
    repository: Annotated[TaskRepository, Depends(get_task_repository)],
) -> TaskService:
    """Provide the service with its repository."""
    return TaskService(repository)
```

`scope="function"` hace que el `commit` ocurra antes de enviar la respuesta. Sin eso, FastAPI respondería 201 aunque después no se pudiera guardar.

### Fase 4 — Tests unitarios

Con el código a la vista, el agente busca lo que el contrato no mostraba: ramas, excepciones y bordes sin cubrir. El repositorio se reemplaza por un doble.

[`tests/unit/tasks/test_service.py`](../../examples/code/fastapi-todo-api/tests/unit/tasks/test_service.py)

```python
async def test_update_task_replaces_every_field(service, repository):
    """What the body leaves out goes back to its default."""
    stored = _task(description="2 l", completed=True)
    repository.get.return_value = stored
    repository.update.return_value = stored

    await service.update_task(1, TaskUpdate(title="Buy bread"))

    repository.update.assert_awaited_once_with(
        stored, title="Buy bread", description=None, completed=False
    )


@pytest.mark.parametrize(
    "use_case",
    [
        lambda service: service.get_task(999),
        lambda service: service.update_task(999, TaskUpdate(title="x")),
        lambda service: service.delete_task(999),
    ],
    ids=["get", "update", "delete"],
)
async def test_missing_task_raises_not_found(service, repository, use_case):
    """Every use case that needs a task fails with the feature exception."""
    repository.get.return_value = None

    with pytest.raises(TaskNotFoundError, match="999 not found"):
        await use_case(service)
```

### Fase 5 — Tests de integración

Los dobles de la fase anterior pueden mentir. Acá se prueba cada conexión entre módulos propios con las piezas reales. En este proyecto las conexiones son dos: la API con el servicio, y el repositorio con la base.

[`tests/integration/tasks/test_router.py`](../../examples/code/fastapi-todo-api/tests/integration/tasks/test_router.py)

```python
class TestTransaction:
    """Tests for the transaction of the request."""

    @pytest.mark.usefixtures("client")
    def test_failed_commit_is_not_answered_as_success(self, monkeypatch):
        """Test the client gets an error, not a 201, if the commit fails."""

        async def broken_commit(_session):
            raise RuntimeError("disk full")

        monkeypatch.setattr("sqlalchemy.ext.asyncio.AsyncSession.commit", broken_commit)

        with TestClient(app, raise_server_exceptions=False) as tolerant_client:
            response = tolerant_client.post(URL, json={"title": "Lost task"})

        assert response.status_code == 500
```

### Fase 6 — Validación BDD

Los escenarios de la Fase 1 se conectan con el código y se ejecutan. Si alguno falla, el error es del código o del acuerdo; el escenario no se toca para que pase. Los pasos usan la API como la usaría el frontend.

[`tests/step_defs/test_task_management_steps.py`](../../examples/code/fastapi-todo-api/tests/step_defs/test_task_management_steps.py)

```python
@then(parsers.parse('the response JSON contains the message "{message}"'))
def check_response_message(context, message):
    """Verify response contains message."""
    data = context['response'].json()
    # Check in detail field (FastAPI error format)
    assert 'detail' in data
    assert message.lower() in data['detail'].lower()


@then("the task no longer exists in the database")
def check_task_deleted(client, context):
    """Verify task no longer exists."""
    response = client.get(f"{URL}/{context['task_id']}")
    assert response.status_code == 404
```

El resultado queda en `reports/bdd-results.xml`.

### Fase 7 — Calidad

Se miden solo los archivos del plan, contra los umbrales de tu `pyproject.toml`. El informe es `quality/reports/US-002-quality.json`. En el ejemplo terminado:

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 9.79 | ≥ 8.0 |
| Cobertura, con ramas | 100 % | ≥ 90 % |
| Complejidad ciclomática máxima | 2 | ≤ 10 |
| Índice de mantenibilidad mínimo | 56.6 | ≥ 20 |

### Fase 8 — Documentación

El agente completa las docstrings públicas y actualiza `CHANGELOG.md`, y también `README.md` o el documento de arquitectura si algo de lo que cuentan cambió.

### Fase 9 — Reporte

Un script arma `docs/reports/US-002-report.md` con los hechos: tareas, tests, métricas y tiempo real por fase. El agente agrega el resumen, la deuda técnica, los próximos pasos y las lecciones. Con tu última aprobación se cierra el tracking.

> Los documentos del ejemplo están en `docs/planning/` y `docs/reporting/`, las carpetas de la versión con la que se creó. El kit actual usa `docs/plans/` y `docs/reports/`. El mapa completo de rutas está en [`artifacts.md`](../../skills/implement-us/artifacts.md).

---

## 5. Probarlo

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

```bash
pytest
```

En el ejemplo terminado pasan 49 tests: 18 unitarios, 25 de integración y 6 BDD.

---

## 6. Verificar la arquitectura

Que los tests pasen no garantiza que el código siga la arquitectura. La [guía del perfil](../../skills/implement-us/guides/fastapi-rest.md) trae comandos para comprobarlo. Todos tienen que dar vacío:

```bash
grep -nE "^(from|import) fastapi|HTTPException" app/api/tasks/service.py
grep -nE "^(from|import) .*(repository|models)" app/api/tasks/router.py
grep -nE "^(from|import) (fastapi|.*schemas)" app/api/tasks/repository.py
grep -n "commit()" app/api/tasks/repository.py
grep -rnE "import validator|class Config:" app/api/tasks/
```

---

## 7. Para seguir

- Filtrar la lista por estado, por ejemplo `?completed=false`.
- Agregar un `PATCH` que cambie solo lo que se envía.
- Pedir autenticación para escribir.
- Pasar a PostgreSQL. Si el repositorio está bien separado, cambia `DATABASE_URL` y poco más.

Escribí cada cambio como una historia nueva, con sus criterios, y corré `/implement-us` otra vez.

---

## 8. Recursos

- [Proyecto terminado](../../examples/code/fastapi-todo-api/) y su [reporte de validación](../../examples/code/fastapi-todo-api/VALIDATION-REPORT.md)
- [Guía de diseño `fastapi-rest`](../../skills/implement-us/guides/fastapi-rest.md)
- [Documentación de `/implement-us`](../skills/implement-us/index.md)
- [Primeros pasos](../user/getting-started.md) e [instalación](../user/installation.md)
- [FastAPI: dependencias con `yield`](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/)
- [SQLAlchemy asíncrono](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
