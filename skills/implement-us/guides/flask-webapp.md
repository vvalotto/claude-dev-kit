# Guía de diseño: flask-webapp

**Perfil:** `customizations/flask-webapp.json` · **Patrón:** BFF (Backend for Frontend) + Server-Side Rendering con Jinja2 y JavaScript vanilla

> Reglas cortas y verificables. El perfil dice **qué archivos se crean o se modifican** (`component_structure`); esta guía dice **cómo se relacionan**. Si el `architecture_doc` del proyecto contradice una regla, manda el documento del proyecto.

## Naturaleza del perfil

La webapp **no tiene lógica de negocio ni base de datos**: obtiene los datos de una API backend y los adapta a la interfaz. Flujo: `Browser → ruta Flask → APIClient → API backend`, y la ruta responde con HTML renderizado.

## Dependencias permitidas

| Componente | Puede importar | No puede importar |
|---|---|---|
| `routes.py` | `flask`, `api_client`, `forms`, `helpers` | `requests` directo |
| `api_client.py` | `requests`, `config` | `flask` (salvo `current_app` para configuración), `routes` |
| `forms.py` | `flask_wtf`, `wtforms` | `api_client`, `routes` |
| `helpers.py` | librería estándar | `flask`, `api_client` |
| Templates | variables que recibe la ruta | llamadas a la API |

## Reglas

1. **Una ruta es delgada:** recibe el request, pide los datos al `APIClient`, maneja el error y llama a `render_template`. Sin lógica de negocio.
2. **Solo el `APIClient` habla con el backend.** Siempre con `timeout`, con la URL tomada de la configuración y con `try/except` ante errores de red o HTTP.
3. **Los templates extienden `base.html`**, no contienen lógica compleja ni llaman a la API.
4. **Todo `POST` pasa por un form de Flask-WTF** con protección CSRF.
5. **Nunca `|safe` sobre datos que vengan de la API o del usuario.** Jinja escapa por defecto y hay que dejarlo así.
6. **Nada hardcodeado:** URLs, claves y puertos salen de `config.py`.
7. **Los assets se enlazan siempre con `url_for('static', filename=…)`.**
8. **Las transformaciones para la vista** (formatear fechas, agrupar datos) viven en `webapp/helpers.py` y se testean como unitarios.
9. **Archivos compartidos:** `routes.py`, `api_client.py` y `forms.py` son compartidos por todos los features. Una tarea sobre ellos **modifica** el archivo (agrega rutas, métodos o forms); solo se crean si no existen.
10. **Los criterios que dependen solo de JavaScript** (abrir un modal, validar en el cliente) no se verifican con BDD: se marcan como "manual" en el plan y se verifican con el checklist de `manual_testing_specifics`. Los escenarios BDD describen lo observable en el servidor: código de estado, contenido HTML, redirección.
11. **Los tests de rutas mockean `APIClient`** y verifican estado, contenido HTML o redirección.

## Anti-patrones

- Un `requests.get(...)` dentro de una ruta.
- Un template con `{{ dato|safe }}` sobre datos externos.
- Una URL del backend escrita en el código.
- Un form HTML a mano que hace `POST` sin token CSRF.
- Lógica de negocio dentro de una ruta o de un template.
- Un feature que crea su propio `routes.py` en vez de agregar sus rutas al existente.

## Cómo verificar

Cada comando debe dar vacío:

```bash
# Regla 2: solo api_client usa requests
grep -rn "import requests\|requests\." webapp/ --include=*.py | grep -v "webapp/api_client.py"
# Regla 5: nada de |safe sobre datos externos (revisar cada resultado)
grep -rn "|safe" webapp/templates/
# Regla 6: URLs del backend hardcodeadas fuera de config
grep -rnE "https?://" webapp/ --include=*.py | grep -v "webapp/config.py"
# Regla 7: assets sin url_for
grep -rnE "(src|href)=\"/?static/" webapp/templates/
```
