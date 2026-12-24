# Reporte de Validación — API de Tareas (TODO)

**Fecha:** 2026-12-24 · **Perfil:** `fastapi-rest` · **Historia:** US-002

Todo lo que sigue se puede repetir con los comandos que se indican, desde la carpeta del proyecto. Las pruebas se corrieron con Python 3.10 y 3.13.

## Tests

```bash
pytest
```

| Suite | Tests |
|---|---|
| Unitarios (`tests/unit/`) | 18 |
| Integración (`tests/integration/`) | 25 |
| BDD (`tests/step_defs/`) | 6 |
| **Total** | **49** |

- **Unitarios:** `TaskService` con un doble del repositorio, y los límites de los schemas.
- **Integración:** los endpoints con `TestClient`, el repositorio contra SQLite y las migraciones, que tienen que dejar el mismo esquema que los modelos.
- **BDD:** los escenarios de `tests/features/US-002-task-management.feature`.

Un test cuida un detalle fácil de perder: si el `commit` falla, el cliente recibe un error y no un 201. Se comprobó que detecta el problema quitando `scope="function"` de `dependencies.py`: el test falla.

## Calidad

```bash
pytest --cov=app --cov-branch
pylint --max-line-length=100 app
radon cc app/ -a
radon mi app/ -s
```

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 9.79 | ≥ 8.0 |
| Cobertura, con ramas | 100 % | ≥ 90 % |
| Complejidad ciclomática máxima | 2 | ≤ 10 |
| Índice de mantenibilidad mínimo | 56.6 | ≥ 20 |

Pylint deja avisos que no se corrigen: `too-few-public-methods` en los schemas y modelos, que solo declaran datos, e `invalid-name` en `SessionLocal`, que es el nombre usual en SQLAlchemy.

## Controles de la guía

Los comandos de "Cómo verificar" de la [guía `fastapi-rest`](../../../skills/implement-us/guides/fastapi-rest.md) dan vacío, como se espera:

```bash
grep -nE "^(from|import) fastapi|HTTPException" app/api/tasks/service.py
grep -nE "^(from|import) .*(repository|models)" app/api/tasks/router.py
grep -nE "^(from|import) (fastapi|.*schemas)" app/api/tasks/repository.py
grep -n "commit()" app/api/tasks/repository.py
grep -rnE "import validator|class Config:" app/api/tasks/
```

## Prueba manual

Se levantó la API con `uvicorn` sobre una base creada con `alembic upgrade head` y se recorrieron las cinco operaciones con `curl`.

## Estado

**Aprobado.** El proyecto cumple los umbrales de calidad y la guía de su perfil.
