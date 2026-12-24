# Tutorial: API REST con Flask — Contactos

**Perfil:** `flask-rest` · **Nivel:** intermedio · **Proyecto terminado:** [`examples/code/flask-contacts-api/`](../../examples/code/flask-contacts-api/)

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

Una API REST para una agenda de contactos, hecha con Flask. El dominio no conoce ni a Flask ni al almacenamiento, y por eso los contactos se pueden guardar en memoria o en un archivo sin tocar el resto.

| Método | Ruta | Qué hace | Respuesta |
|---|---|---|---|
| GET | `/api/contacts` | Lista los contactos | 200 |
| GET | `/api/contacts/{id}` | Devuelve un contacto | 200, 404 |
| POST | `/api/contacts` | Crea un contacto | 201, 400 |
| PUT | `/api/contacts/{id}` | Reemplaza todos los campos | 200, 400, 404 |
| PATCH | `/api/contacts/{id}` | Cambia solo los campos enviados | 200, 400, 404 |
| DELETE | `/api/contacts/{id}` | Elimina un contacto | 204, 404 |
| GET | `/health` | Dice si la API está viva | 200 |

Un contacto tiene `nombre`, `email` y `telefono`. Los tres son obligatorios. Los errores siempre llegan como `{"error": "..."}`.

```
main.py                        # punto de entrada (puerto 5001)
app/
├── __init__.py                # create_app(): elige el repositorio y une las capas
├── general/contacts/          # dominio, sin Flask
│   ├── contact.py             # Contact: no puede existir con datos inválidos
│   ├── repositorio.py         # ContactRepository (interfaz)
│   ├── service.py             # casos de uso
│   └── exceptions.py
├── datos/contacts/            # implementaciones del repositorio
│   ├── memoria.py
│   ├── persistidor_json.py
│   └── mapper.py
└── servicios/contacts/        # HTTP
    ├── api.py                 # rutas; reciben el servicio
    └── errors.py              # excepciones → JSON
tests/
├── unit/contacts/             # Contact, y el servicio con doble del repositorio
├── integration/contacts/      # API completa y los dos repositorios
├── features/
└── step_defs/
```

`servicios` y `datos` dependen de `general`; `general` no depende de nadie. La interfaz `ContactRepository` está del lado del dominio: el dominio dice qué necesita y `datos` lo cumple. El único archivo que conoce las tres carpetas es `app/__init__.py`.

---

## 2. Preparar el proyecto

Necesitás Python 3.10 o superior, Git y Claude Code.

```bash
mkdir flask-contacts-api && cd flask-contacts-api
git init
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

Instalá las dependencias del proyecto y de sus pruebas. La lista está en el [`requirements.txt`](../../examples/code/flask-contacts-api/requirements.txt) del ejemplo:

```bash
pip install -r requirements.txt
```

Instalá el kit con el perfil `flask-rest`:

```bash
git clone https://github.com/vvalotto/claude-dev-kit.git ~/.claude-dev-kit
python ~/.claude-dev-kit/install/installer.py --profile flask-rest --yes
```

El instalador crea la carpeta `.claude/` con los skills, las plantillas, el tracking y el perfil activo.

---

## 3. La historia de usuario

El kit no escribe la historia: parte de una ya especificada. Guardala en `historias-usuario/US-055.md` ([versión completa](../../examples/code/flask-contacts-api/historias-usuario/US-055.md)):

> **Como** desarrollador frontend, **quiero** una API REST para gestionar contactos, **para** construir una aplicación de agenda de contactos.

- **AC1** `GET /api/contacts` lista los contactos
- **AC2** `GET /api/contacts/{id}` devuelve un contacto, o 404
- **AC3** `POST /api/contacts` crea un contacto y devuelve su ID
- **AC4** `PUT /api/contacts/{id}` reemplaza un contacto y `PATCH` cambia solo lo enviado, o 404
- **AC5** `DELETE /api/contacts/{id}` elimina un contacto, o 404
- **AC6** Un email con formato inválido se rechaza con 400
- **AC7** Todos los errores se devuelven en JSON

Los criterios mandan sobre todo lo que sigue. Cada uno tiene que poder comprobarse: si no sabés cómo lo probarías, todavía no está listo.

---

## 4. Las 10 fases

Abrí Claude Code en la carpeta del proyecto y ejecutá:

```bash
/implement-us US-055
```

Al final de cada fase, salvo la 0, el agente te pide una aprobación. Respondés con una de tres palabras: **`aprobar`**, **`ajustar`** con una indicación, o **`rechazar`**. Un "ok" no alcanza para avanzar.

### Fase 0 — Preparación

El agente comprueba que estén las herramientas, lee la historia, detecta el perfil y te pregunta lo que falte, por ejemplo si la historia lleva BDD. Deja el resultado en `docs/plans/US-055-context.md` y empieza a medir el tiempo real.

### Fase 1 — Escenarios BDD

Los criterios se convierten en ejemplos concretos, en `tests/features/`. Este es uno de los 10:

[`tests/features/US-055-contacts.feature`](../../examples/code/flask-contacts-api/tests/features/US-055-contacts.feature)

```gherkin
  Escenario: Intentar crear contacto con email inválido
    Cuando creo un contacto con nombre "María García" email "email-invalido" telefono "555-5678"
    Entonces recibo un código de estado 400
    Y la respuesta contiene un campo "error"
    Y el mensaje de error menciona "email"
```

**Qué mirar antes de aprobar:** que estén los errores y no solo el camino feliz. De los diez escenarios, cinco son de rechazo.

### Fase 2 — Plan

El plan queda en `docs/plans/US-055-plan.md`. Dice *qué* se construye: 6 tareas, cada una con sus archivos, su contrato y los criterios que cubre. Un fragmento:

```markdown
- [ ] T2 — ContactRepository (interfaz)
  - `app/general/contacts/repositorio.py`: lo que el dominio necesita del almacenamiento
  - Contrato:
    - `get_all() -> List[Contact]`
    - `get_by_id(contact_id: int) -> Optional[Contact]`
    - `create(contact: Contact) -> Contact`
    - `update(contact: Contact) -> Contact`
    - `delete(contact_id: int) -> bool`
  - Cubre: AC1, AC2, AC3, AC4, AC5
- [ ] T3 — ContactService (servicio)
  - `app/general/contacts/service.py`: casos de uso, sin Flask
  - Contrato:
    - `ContactService.list_contacts() -> List[Contact]`
    - `ContactService.get_contact(contact_id: int) -> Contact` — `ContactNotFoundError`
    - `ContactService.create_contact(data) -> Contact` — `ContactValidationError`
    - `ContactService.replace_contact(contact_id: int, data) -> Contact` — ambas
    - `ContactService.modify_contact(contact_id: int, data) -> Contact` — ambas
    - `ContactService.delete_contact(contact_id: int) -> None` — `ContactNotFoundError`
  - Cubre: AC1, AC2, AC3, AC4, AC5
```

**Qué mirar antes de aprobar:** el orden. La interfaz del repositorio va antes que el servicio, y las implementaciones después: primero lo que se necesita, después quién lo resuelve. El [plan completo](../../examples/code/flask-contacts-api/docs/planning/US-055-plan.md) está en el ejemplo.

### Fase 3 — Código, con la prueba primero

Por cada tarea, el agente deriva los casos de prueba del contrato, los escribe, los ve fallar y recién entonces programa. Aprobás componente por componente.

El contacto se valida al crearse. No hay forma de tener uno inválido dando vueltas:

[`app/general/contacts/contact.py`](../../examples/code/flask-contacts-api/app/general/contacts/contact.py)

```python
class Contact:
    ...

    def __post_init__(self) -> None:
        """Validate the invariants of a contact."""
        for field in EDITABLE_FIELDS:
            value = getattr(self, field)
            if not isinstance(value, str) or not value.strip():
                raise ContactValidationError(f'{field} is required')
        if not _EMAIL_PATTERN.fullmatch(self.email):
            raise ContactValidationError(f'Invalid email format: {self.email}')
```

El servicio trabaja contra la interfaz, sin saber dónde se guarda:

[`app/general/contacts/service.py`](../../examples/code/flask-contacts-api/app/general/contacts/service.py)

```python
class ContactService:
    ...

    def replace_contact(self, contact_id: int, data: Mapping[str, Any]) -> Contact:
        """
        Replace every field of a contact (PUT).

        Raises:
            ContactNotFoundError: If the contact does not exist
            ContactValidationError: If the data is not valid
        """
        self.get_contact(contact_id)
        return self._repository.update(replace(Contact.from_dict(data), id=contact_id))

    def modify_contact(self, contact_id: int, data: Mapping[str, Any]) -> Contact:
        """
        Change only the fields present in data (PATCH).

        Raises:
            ContactNotFoundError: If the contact does not exist
            ContactValidationError: If the data is not valid
        """
        changes = {field: data[field] for field in EDITABLE_FIELDS if field in data}
        return self._repository.update(replace(self.get_contact(contact_id), **changes))
```

Las rutas reciben el servicio armado. Traducen, y nada más. Las excepciones se convierten en respuestas en `errors.py`:

[`app/servicios/contacts/errors.py`](../../examples/code/flask-contacts-api/app/servicios/contacts/errors.py)

```python
def register_error_handlers(app: Flask) -> None:
    """Register the error handlers in the application."""

    @app.errorhandler(ContactNotFoundError)
    def handle_not_found(error: ContactNotFoundError):
        return jsonify({'error': str(error)}), 404

    @app.errorhandler(ContactValidationError)
    def handle_validation(error: ContactValidationError):
        return jsonify({'error': str(error)}), 400

    @app.errorhandler(HTTPException)
    def handle_http(error: HTTPException):
        """Answer JSON, not HTML, when Flask itself rejects the request."""
        return jsonify({'error': error.description}), error.code
```

Y un solo lugar elige la implementación:

[`app/__init__.py`](../../examples/code/flask-contacts-api/app/__init__.py)

```python
def _create_contact_repository(config: Mapping[str, Any]) -> ContactRepository:
    """Choose the repository implementation from the configuration."""
    if config['CONTACTS_STORAGE'] == 'json':
        return ContactRepositoryJson(config['CONTACTS_FILE'])
    return ContactRepositoryMemory()
```

### Fase 4 — Tests unitarios

Con el código a la vista, el agente busca lo que el contrato no mostraba: ramas, excepciones y bordes sin cubrir. El doble se crea con `create_autospec`, así falla si el servicio llama a un método que la interfaz no tiene.

[`tests/unit/contacts/test_service.py`](../../examples/code/flask-contacts-api/tests/unit/contacts/test_service.py)

```python
@pytest.fixture
def repository():
    """Double of the repository, with Ana stored."""
    double = create_autospec(ContactRepository, instance=True)
    double.get_by_id.return_value = ANA
    double.update.side_effect = lambda contact: contact
    return double


def test_replace_contact_requires_every_field(service, repository):
    """PUT with a missing field is invalid."""
    with pytest.raises(ContactValidationError):
        service.replace_contact(1, {'telefono': '555-0000'})

    repository.update.assert_not_called()


def test_modify_contact_changes_only_the_fields_sent(service):
    """PATCH keeps what was not sent."""
    modified = service.modify_contact(1, {'telefono': '555-9999'})

    assert modified == Contact(
        id=1, nombre='Ana', email='ana@example.com', telefono='555-9999'
    )
```

### Fase 5 — Tests de integración

Los dobles de la fase anterior pueden mentir. Acá se prueba cada conexión entre módulos propios con las piezas reales. Los dos repositorios tienen que comportarse igual, así que comparten los tests:

[`tests/integration/contacts/test_repositories.py`](../../examples/code/flask-contacts-api/tests/integration/contacts/test_repositories.py)

```python
@pytest.fixture(params=['memoria', 'json'])
def repository(request, tmp_path):
    """Each implementation, empty."""
    if request.param == 'json':
        return ContactRepositoryJson(tmp_path / 'contacts.json')
    return ContactRepositoryMemory()


def test_id_of_a_deleted_contact_is_not_reused(repository):
    """An old link never points to another person."""
    repository.delete(repository.create(ANA).id)

    assert repository.create(EVA).id == 2
```

### Fase 6 — Validación BDD

Los escenarios de la Fase 1 se conectan con el código y se ejecutan. Si alguno falla, el error es del código o del acuerdo; el escenario no se toca para que pase. Los pasos hablan español, como los escenarios.

[`tests/step_defs/test_contacts_steps.py`](../../examples/code/flask-contacts-api/tests/step_defs/test_contacts_steps.py)

```python
@then(parsers.parse('recibo un código de estado {status_code:d}'))
def check_status_code(api_response, status_code):
    """Check response status code."""
    assert api_response.status_code == status_code, \
        f"Expected {status_code}, got {api_response.status_code}"


@then('el mensaje de error menciona "email"')
def check_error_mentions_email(api_response):
    """Check error message mentions email."""
    data = api_response.get_json()
    error_msg = data.get('error', '').lower()
    assert 'email' in error_msg, \
        f"Error message should mention 'email': {error_msg}"
```

El resultado queda en `reports/bdd-results.xml`.

### Fase 7 — Calidad

Se miden solo los archivos del plan, contra los umbrales de tu `pyproject.toml`. El informe es `quality/reports/US-055-quality.json`. En el ejemplo terminado:

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 10.00 | ≥ 8.0 |
| Cobertura, con ramas | 100 % | ≥ 90 % |
| Complejidad ciclomática máxima | 5 | ≤ 10 |
| Índice de mantenibilidad mínimo | 55.6 | ≥ 20 |

### Fase 8 — Documentación

El agente completa las docstrings públicas y actualiza `CHANGELOG.md`, y también `README.md` o el documento de arquitectura si algo de lo que cuentan cambió.

### Fase 9 — Reporte

Un script arma `docs/reports/US-055-report.md` con los hechos: tareas, tests, métricas y tiempo real por fase. El agente agrega el resumen, la deuda técnica, los próximos pasos y las lecciones. Con tu última aprobación se cierra el tracking.

> Los documentos del ejemplo están en `docs/planning/` y `docs/reporting/`, las carpetas de la versión con la que se creó. El kit actual usa `docs/plans/` y `docs/reports/`. El mapa completo de rutas está en [`artifacts.md`](../../skills/implement-us/artifacts.md).

---

## 5. Probarlo

```bash
python main.py
```

En otra terminal:

```bash
curl -X POST http://localhost:5001/api/contacts \
  -H "Content-Type: application/json" \
  -d '{"nombre": "Ana", "email": "ana@example.com", "telefono": "555-1234"}'
# {"email":"ana@example.com","id":1,"nombre":"Ana","telefono":"555-1234"}

curl http://localhost:5001/api/contacts/9
# {"error":"Contact 9 not found"}
```

Por defecto los contactos viven en memoria y se pierden al cerrar. Para guardarlos en un archivo:

```bash
CONTACTS_STORAGE=json CONTACTS_FILE=contacts.json python main.py
```

```bash
pytest
```

En el ejemplo terminado pasan 95 tests: 35 unitarios, 50 de integración y 10 BDD.

---

## 6. Verificar la arquitectura

Que los tests pasen no garantiza que el código siga la arquitectura. La [guía del perfil](../../skills/implement-us/guides/flask-rest.md) trae comandos para comprobarlo. Todos tienen que dar vacío:

```bash
grep -rnE "^(from|import) (flask|app\.servicios|app\.datos)" app/general/contacts/
grep -rnE "^(from|import) (flask|app\.servicios)" app/datos/contacts/
grep -rnE "^(from|import) app\.datos\.contacts\.(memoria|persistidor|db)" app/servicios/contacts/
grep -n "^class .*Error" app/servicios/contacts/errors.py
```

---

## 7. Para seguir

- Buscar contactos por nombre.
- Rechazar dos contactos con el mismo email.
- Agregar un repositorio sobre SQLite. Si las capas están bien separadas, solo se tocan `app/datos/` y `app/__init__.py`.

Escribí cada cambio como una historia nueva, con sus criterios, y corré `/implement-us` otra vez.

---

## 8. Recursos

- [Proyecto terminado](../../examples/code/flask-contacts-api/) y su [reporte de validación](../../examples/code/flask-contacts-api/VALIDATION-REPORT.md)
- [Guía de diseño `flask-rest`](../../skills/implement-us/guides/flask-rest.md)
- [Documentación de `/implement-us`](../skills/implement-us/index.md)
- [Primeros pasos](../user/getting-started.md) e [instalación](../user/installation.md)
- [Decisión de arquitectura del ejemplo](../../examples/code/flask-contacts-api/docs/architecture/ADR-001-flask-blueprint-architecture.md)
- [Flask: application factories](https://flask.palletsprojects.com/en/stable/patterns/appfactories/)
