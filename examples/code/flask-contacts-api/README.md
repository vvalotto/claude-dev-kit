# API REST de Contactos

Una API REST para una agenda de contactos, hecha con Flask. El dominio no conoce ni a Flask ni al almacenamiento, y por eso los contactos se pueden guardar en memoria o en un archivo sin tocar el resto.

Es el proyecto de ejemplo del perfil `flask-rest` de [Claude Dev Kit](../../../README.md).

## Qué hace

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

## Instalación

Requiere Python 3.10 o superior.

```bash
cd examples/code/flask-contacts-api
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Uso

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

## Estructura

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

## Tests

```bash
pytest                      # todos: 95
pytest tests/unit           # unitarios: 35
pytest tests/integration    # integración: 50
pytest tests/step_defs      # BDD: 10
```

## Calidad

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 10.00 | ≥ 8.0 |
| Cobertura, con ramas | 100 % | ≥ 90 % |
| Complejidad ciclomática máxima | 5 | ≤ 10 |
| Índice de mantenibilidad mínimo | 55.6 | ≥ 20 |

Cómo se midió: [VALIDATION-REPORT.md](VALIDATION-REPORT.md).

## Documentos

- [Historia de usuario](historias-usuario/US-055.md)
- [Plan de implementación](docs/planning/US-055-plan.md)
- [Decisión de arquitectura](docs/architecture/ADR-001-flask-blueprint-architecture.md)
- [Reporte de la historia](docs/reporting/US-055-report.md)
- [Reporte de validación](VALIDATION-REPORT.md)
- [Tutorial](../../../docs/examples/flask-rest-api-project.md)
- [Guía de diseño del perfil](../../../skills/implement-us/guides/flask-rest.md)
