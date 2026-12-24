# Aplicación de Blog

Un blog con páginas HTML, hecho con Flask, Jinja2 y Flask-WTF. La aplicación web no guarda nada: pide los datos por HTTP a un backend. El proyecto trae uno de demostración, en memoria.

Es el proyecto de ejemplo del perfil `flask-webapp` de [Claude Dev Kit](../../../README.md).

## Qué hace

| Ruta | Qué muestra |
|---|---|
| `/` | La lista de posts, de a 10 por página |
| `/post/{id}` | Un post |
| `/post/new` | El formulario para crear |
| `/post/{id}/edit` | El formulario para editar |
| `/post/{id}/delete` | La confirmación para eliminar |

Los formularios se validan en el servidor y llevan un token contra CSRF. Si el backend no responde, el usuario ve una página de error y el detalle técnico queda en el log.

## Instalación

Requiere Python 3.10 o superior.

```bash
cd examples/code/flask-blog-app
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Uso

El backend y la aplicación web son dos procesos. En una terminal:

```bash
python -m backend.blog_api      # http://localhost:5050
```

Y en otra:

```bash
python main.py                  # http://localhost:5001
```

Abrí <http://localhost:5001>. Se configura con variables de entorno: `API_BASE_URL`, `API_TIMEOUT` (5 segundos por defecto), `SECRET_KEY` y `WEBAPP_ENV`. Con `WEBAPP_ENV=production`, la aplicación no arranca si falta `SECRET_KEY`.

## Estructura

```
main.py                        # punto de entrada (puerto 5001)
webapp/
├── __init__.py                # create_app() y páginas de error
├── config.py                  # valores del entorno
├── routes.py                  # main_bp: arma las páginas
├── forms.py                   # validación y CSRF
├── api_client.py              # único módulo que habla con el backend
├── helpers.py                 # funciones puras para la vista
├── templates/                 # base.html, posts/ y errors/
└── static/css/style.css
backend/
└── blog_api.py                # backend de demostración, en memoria
tests/
├── unit/                      # formularios, helpers, configuración y cliente
├── integration/               # rutas, y cliente contra el backend real
├── features/
└── step_defs/                 # la aplicación completa, contra el backend real
```

`webapp/` no importa nada de `backend/`: solo conoce su dirección. Todo el HTTP pasa por `APIClient`, que pone un tiempo máximo a cada pedido y convierte cualquier falla en `BackendError`. Las rutas no saben que existe `requests`.

## Tests

```bash
pytest                      # todos: 69
pytest tests/unit           # unitarios: 29
pytest tests/integration    # integración: 30
pytest tests/step_defs      # BDD: 10
```

## Calidad

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 9.70 | ≥ 8.0 |
| Cobertura, con ramas | 100 % | ≥ 90 % |
| Complejidad ciclomática máxima | 4 | ≤ 10 |
| Índice de mantenibilidad mínimo | 48.9 | ≥ 20 |

Cómo se midió: [VALIDATION-REPORT.md](VALIDATION-REPORT.md).

## Documentos

- [Historia de usuario](historias-usuario/US-056.md)
- [Plan de implementación](docs/planning/US-056-plan.md)
- [Decisión de arquitectura](docs/architecture/ADR-001-flask-webapp-architecture.md)
- [Reporte de la historia](docs/reporting/US-056-report.md)
- [Reporte de validación](VALIDATION-REPORT.md)
- [Tutorial](../../../docs/examples/flask-webapp-project.md)
- [Guía de diseño del perfil](../../../skills/implement-us/guides/flask-webapp.md)
