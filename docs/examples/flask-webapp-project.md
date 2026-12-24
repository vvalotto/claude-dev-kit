# Tutorial: Aplicación web con Flask — Blog

**Perfil:** `flask-webapp` · **Nivel:** intermedio · **Proyecto terminado:** [`examples/code/flask-blog-app/`](../../examples/code/flask-blog-app/)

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

Un blog con páginas HTML, hecho con Flask, Jinja2 y Flask-WTF. La aplicación web no guarda nada: pide los datos por HTTP a un backend. El proyecto trae uno de demostración, en memoria.

| Ruta | Qué muestra |
|---|---|
| `/` | La lista de posts, de a 10 por página |
| `/post/{id}` | Un post |
| `/post/new` | El formulario para crear |
| `/post/{id}/edit` | El formulario para editar |
| `/post/{id}/delete` | La confirmación para eliminar |

Los formularios se validan en el servidor y llevan un token contra CSRF. Si el backend no responde, el usuario ve una página de error y el detalle técnico queda en el log.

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

---

## 2. Preparar el proyecto

Necesitás Python 3.10 o superior, Git y Claude Code.

```bash
mkdir flask-blog-app && cd flask-blog-app
git init
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

Instalá las dependencias del proyecto y de sus pruebas. La lista está en el [`requirements.txt`](../../examples/code/flask-blog-app/requirements.txt) del ejemplo:

```bash
pip install -r requirements.txt
```

Instalá el kit con el perfil `flask-webapp`:

```bash
git clone https://github.com/vvalotto/claude-dev-kit.git ~/.claude-dev-kit
python ~/.claude-dev-kit/install/installer.py --profile flask-webapp --yes
```

El instalador crea la carpeta `.claude/` con los skills, las plantillas, el tracking y el perfil activo.

---

## 3. La historia de usuario

El kit no escribe la historia: parte de una ya especificada. Guardala en `historias-usuario/US-056.md` ([versión completa](../../examples/code/flask-blog-app/historias-usuario/US-056.md)):

> **Como** usuario, **quiero** una aplicación web de blog, **para** publicar y leer artículos.

- **AC1** La página principal lista los posts, por páginas
- **AC2** Cada post tiene su página de detalle
- **AC3** Un formulario crea un post
- **AC4** Un formulario edita un post existente
- **AC5** Eliminar un post pide confirmación
- **AC6** Los formularios validan: campos requeridos y contenido de 10 caracteres o más
- **AC7** Las páginas son HTML y CSS, no una API
- **AC8** Un mensaje informa el éxito o el error de cada acción

Los criterios mandan sobre todo lo que sigue. Cada uno tiene que poder comprobarse: si no sabés cómo lo probarías, todavía no está listo.

---

## 4. Las 10 fases

Abrí Claude Code en la carpeta del proyecto y ejecutá:

```bash
/implement-us US-056
```

Al final de cada fase, salvo la 0, el agente te pide una aprobación. Respondés con una de tres palabras: **`aprobar`**, **`ajustar`** con una indicación, o **`rechazar`**. Un "ok" no alcanza para avanzar.

### Fase 0 — Preparación

El agente comprueba que estén las herramientas, lee la historia, detecta el perfil y te pregunta lo que falte, por ejemplo si la historia lleva BDD. Deja el resultado en `docs/plans/US-056-context.md` y empieza a medir el tiempo real.

### Fase 1 — Escenarios BDD

Los criterios se convierten en ejemplos concretos, en `tests/features/`. Este es uno de los 10:

[`tests/features/US-056-blog.feature`](../../examples/code/flask-blog-app/tests/features/US-056-blog.feature)

```gherkin
  Scenario: Delete post with confirmation
    Given a post exists with title "Post to Delete" content "This post will be deleted" author "Admin"
    When I click on the post "Post to Delete"
    And I click "Delete"
    Then I see the delete confirmation page
    And I see the confirmation message for "Post to Delete"
    When I confirm deletion
    Then I see the success message "Post eliminado exitosamente"
    And I do not see the post "Post to Delete" in the list
```

**Qué mirar antes de aprobar:** que cuente lo que el usuario ve, no cómo está hecho por dentro. El escenario habla de un botón y un mensaje, no de un `POST`.

### Fase 2 — Plan

El plan queda en `docs/plans/US-056-plan.md`. Dice *qué* se construye: 6 tareas, cada una con sus archivos, su contrato y los criterios que cubre. Un fragmento:

```markdown
- [ ] T3 — APIClient (cliente HTTP)
  - `webapp/api_client.py`: único módulo que usa `requests`
  - Contrato:
    - `APIClient.get_posts(page: int, per_page: int) -> dict` — `BackendError`
    - `APIClient.get_post(post_id: int) -> Optional[dict]` — `BackendError`
    - `APIClient.create_post(post: dict) -> dict` — `BackendError`
    - `APIClient.update_post(post_id: int, post: dict) -> bool` — `BackendError`
    - `APIClient.delete_post(post_id: int) -> bool` — `BackendError`
  - Cubre: AC1, AC2, AC3, AC4, AC5
- [ ] T4 — Rutas (blueprint)
  - `webapp/routes.py`: `main_bp`
  - Contrato:
    - `GET /`, `GET /post/{id}`, `GET y POST /post/new`, `GET y POST /post/{id}/edit`, `GET y POST /post/{id}/delete`
  - Cubre: AC1, AC2, AC3, AC4, AC5, AC8
```

**Qué mirar antes de aprobar:** que cada operación con el backend diga qué pasa si falla. Una aplicación que consume una API falla más seguido por la red que por su propio código. El [plan completo](../../examples/code/flask-blog-app/docs/planning/US-056-plan.md) está en el ejemplo.

### Fase 3 — Código, con la prueba primero

Por cada tarea, el agente deriva los casos de prueba del contrato, los escribe, los ve fallar y recién entonces programa. Aprobás componente por componente.

Todo pedido al backend pasa por un solo método:

[`webapp/api_client.py`](../../examples/code/flask-blog-app/webapp/api_client.py)

```python
class APIClient:
    ...

    def _request(self, method: str, url: str, **kwargs: Any) -> requests.Response:
        """
        Send a request. A 404 on a post is an answer, not an error.

        Raises:
            BackendError: On network errors, timeouts and HTTP errors
        """
        try:
            response = requests.request(method, url, timeout=self._timeout, **kwargs)
            if response.status_code != 404 or url == self._posts_url:
                response.raise_for_status()
        except requests.RequestException as error:
            raise BackendError(str(error)) from error
        return response
```

La ruta queda como un relato: buscar, validar, guardar, avisar.

[`webapp/routes.py`](../../examples/code/flask-blog-app/webapp/routes.py)

```python
@main_bp.route('/post/<int:post_id>/edit', methods=['GET', 'POST'])
def post_edit(post_id: int):
    """Display the edit form with the current data (GET) and update the post (POST)."""
    api = _api()
    post = api.get_post(post_id)
    if post is None:
        return _post_not_found()

    form = PostForm(data=post)

    if form.validate_on_submit():
        if not api.update_post(post_id, form.to_post()):
            return _post_not_found()
        flash('Post actualizado exitosamente', 'success')
        return redirect(url_for('main.post_detail', post_id=post_id))

    return render_template('posts/form.html', form=form, mode='edit', post=post)
```

Eliminar también usa un formulario. No tiene campos: existe para llevar el token CSRF, sin el cual otro sitio podría borrar posts en nombre del usuario.

[`webapp/forms.py`](../../examples/code/flask-blog-app/webapp/forms.py)

```python
class DeleteForm(FlaskForm):
    """Confirmation of a deletion. It has no fields: it carries the CSRF token."""

    submit = SubmitField('Sí, Eliminar Post')
```

### Fase 4 — Tests unitarios

Con el código a la vista, el agente busca lo que el contrato no mostraba: ramas, excepciones y bordes sin cubrir. `requests` se reemplaza por un doble para probar lo que cuesta provocar de verdad, como un tiempo de espera agotado.

[`tests/unit/test_api_client.py`](../../examples/code/flask-blog-app/tests/unit/test_api_client.py)

```python
def test_missing_post_is_an_answer(client, request_mock):
    """A 404 on a post is not an error of the backend."""
    request_mock.return_value = _response(404)

    assert client.get_post(9) is None
    assert client.update_post(9, POST) is False
    assert client.delete_post(9) is False


@pytest.mark.parametrize('error', [requests.ConnectionError, requests.Timeout])
def test_network_errors_become_backend_errors(client, request_mock, error):
    """Nobody outside the client has to know about requests."""
    request_mock.side_effect = error

    with pytest.raises(BackendError):
        client.create_post(POST)
```

### Fase 5 — Tests de integración

Los dobles de la fase anterior pueden mentir. Acá se prueba cada conexión entre módulos propios con las piezas reales. Las rutas se prueban con un doble de `APIClient`, y `APIClient` contra un backend que corre.

[`tests/integration/test_routes.py`](../../examples/code/flask-blog-app/tests/integration/test_routes.py)

```python
class TestDetail:
    ...

    def test_content_is_escaped(self, client, api):
        """The HTML written by a user is shown, not executed."""
        api.get_post.return_value = {**POST, 'content': '<script>alert(1)</script>\nend'}

        page = client.get('/post/1').text

        assert '<script>' not in page
        assert '&lt;script&gt;alert(1)&lt;/script&gt;\nend' in page


class TestCsrf:
    ...

    def test_delete_without_token_is_rejected(self, client, api):
        """Another site cannot delete posts for the user."""
        api.get_post.return_value = POST

        client.post('/post/1/delete')

        api.delete_post.assert_not_called()
```

[`tests/integration/test_api_client.py`](../../examples/code/flask-blog-app/tests/integration/test_api_client.py)

```python
def test_create_and_get(api_client):
    """What is created is read back unchanged, with its ID and date."""
    created = api_client.create_post(POST)

    assert created['id'] == 1
    assert {name: created[name] for name in POST} == POST
    assert api_client.get_post(1) == created
```

### Fase 6 — Validación BDD

Los escenarios de la Fase 1 se conectan con el código y se ejecutan. Si alguno falla, el error es del código o del acuerdo; el escenario no se toca para que pase. Acá no hay dobles: la aplicación web habla con el backend de demostración.

[`tests/step_defs/test_blog_steps.py`](../../examples/code/flask-blog-app/tests/step_defs/test_blog_steps.py)

```python
@when(parsers.parse('I click on the post "{title}"'))
def click_post(client, browser, title):
    """Find the post in the list and follow its link."""
    link = re.search(rf'href="/post/(\d+)">{re.escape(title)}<', client.get('/').text)
    browser.post_id = int(link[1])
    browser.response = client.get(f'/post/{browser.post_id}')


@when(parsers.re('I click "(?:Save|Update)"'))
def submit_form(client, browser):
    """Send the form to the address of the current page."""
    path = browser.response.request.path
    browser.response = client.post(path, data=browser.form, follow_redirects=True)


@then(parsers.parse('I do not see the post "{title}" in the list'))
def not_see_post(client, title):
    """The list does not show the post."""
    assert f'>{title}</a>' not in client.get('/').text
```

El resultado queda en `reports/bdd-results.xml`.

### Fase 7 — Calidad

Se miden solo los archivos del plan, contra los umbrales de tu `pyproject.toml`. El informe es `quality/reports/US-056-quality.json`. En el ejemplo terminado:

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 9.70 | ≥ 8.0 |
| Cobertura, con ramas | 100 % | ≥ 90 % |
| Complejidad ciclomática máxima | 4 | ≤ 10 |
| Índice de mantenibilidad mínimo | 48.9 | ≥ 20 |

### Fase 8 — Documentación

El agente completa las docstrings públicas y actualiza `CHANGELOG.md`, y también `README.md` o el documento de arquitectura si algo de lo que cuentan cambió.

### Fase 9 — Reporte

Un script arma `docs/reports/US-056-report.md` con los hechos: tareas, tests, métricas y tiempo real por fase. El agente agrega el resumen, la deuda técnica, los próximos pasos y las lecciones. Con tu última aprobación se cierra el tracking.

> Los documentos del ejemplo están en `docs/planning/` y `docs/reporting/`, las carpetas de la versión con la que se creó. El kit actual usa `docs/plans/` y `docs/reports/`. El mapa completo de rutas está en [`artifacts.md`](../../skills/implement-us/artifacts.md).

---

## 5. Probarlo

El backend y la aplicación web son dos procesos. En una terminal:

```bash
python -m backend.blog_api      # http://localhost:5050
```

Y en otra:

```bash
python main.py                  # http://localhost:5001
```

Abrí <http://localhost:5001>. Se configura con variables de entorno: `API_BASE_URL`, `API_TIMEOUT` (5 segundos por defecto), `SECRET_KEY` y `WEBAPP_ENV`. Con `WEBAPP_ENV=production`, la aplicación no arranca si falta `SECRET_KEY`.

```bash
pytest
```

En el ejemplo terminado pasan 69 tests: 29 unitarios, 30 de integración y 10 BDD.

---

## 6. Verificar la arquitectura

Que los tests pasen no garantiza que el código siga la arquitectura. La [guía del perfil](../../skills/implement-us/guides/flask-webapp.md) trae comandos para comprobarlo. Todos tienen que dar vacío:

```bash
grep -rn "import requests\|requests\." webapp/ --include=*.py | grep -v "webapp/api_client.py"
grep -rn "|safe" webapp/templates/
grep -rnE "https?://" webapp/ --include=*.py | grep -v "webapp/config.py"
grep -rnE "(src|href)=\"/?static/" webapp/templates/
```

---

## 7. Para seguir

- Buscar posts por título.
- Agregar comentarios.
- Pedir inicio de sesión para escribir.
- Reemplazar el backend de demostración por uno real, por ejemplo hecho con el perfil `flask-rest` o `fastapi-rest`.

Escribí cada cambio como una historia nueva, con sus criterios, y corré `/implement-us` otra vez.

---

## 8. Recursos

- [Proyecto terminado](../../examples/code/flask-blog-app/) y su [reporte de validación](../../examples/code/flask-blog-app/VALIDATION-REPORT.md)
- [Guía de diseño `flask-webapp`](../../skills/implement-us/guides/flask-webapp.md)
- [Documentación de `/implement-us`](../skills/implement-us/index.md)
- [Primeros pasos](../user/getting-started.md) e [instalación](../user/installation.md)
- [Decisión de arquitectura del ejemplo](../../examples/code/flask-blog-app/docs/architecture/ADR-001-flask-webapp-architecture.md)
- [Flask-WTF: protección CSRF](https://flask-wtf.readthedocs.io/en/stable/csrf/)
- [Jinja2: escapado de HTML](https://jinja.palletsprojects.com/en/stable/templates/#html-escaping)
