# Plan de Implementación: US-056 - Aplicación de Blog

> Reescrito el 2026-12-24, cuando el ejemplo se alineó con la guía de su perfil. Usa el formato vigente de `/implement-us`.

## Información de la Historia

**US:** US-056  
**Título:** Aplicación de Blog  
**Prioridad:** Media  
**Puntos:** 3  
**Perfil:** flask-webapp  
**Patrón:** BFF: rutas y templates sobre un backend HTTP

## Resumen

**Como** usuario  
**Quiero** una aplicación web de blog  
**Para** publicar y leer artículos

## Trazabilidad

| Criterio | Descripción | Tareas |
|---|---|---|
| AC1 | La página principal lista los posts, por páginas | T1, T3, T4, T5 |
| AC2 | Cada post tiene su página de detalle | T1, T3, T4, T5 |
| AC3 | Un formulario crea un post | T2, T3, T4, T5 |
| AC4 | Un formulario edita un post existente | T2, T3, T4, T5 |
| AC5 | Eliminar un post pide confirmación | T2, T3, T4, T5 |
| AC6 | Los formularios validan: campos requeridos y contenido de 10 caracteres o más | T2 |
| AC7 | Las páginas son HTML y CSS, no una API | T5, T6 |
| AC8 | Un mensaje informa el éxito o el error de cada acción | T4, T5, T6 |

## Tareas

- [x] T1 — Helpers (funciones puras)
  - `webapp/helpers.py`: adaptan los datos a la vista
  - Contrato:
    - `format_datetime(value: str) -> str`
    - `excerpt(text: str, length: int) -> str`
    - `count_pages(total: int, per_page: int) -> int`
  - Cubre: AC1, AC2
- [x] T2 — Formularios (formulario)
  - `webapp/forms.py`: validación y CSRF
  - Contrato:
    - `PostForm.to_post() -> dict[str, str]`
    - `DeleteForm` — sin campos: solo lleva el token CSRF
  - Cubre: AC3, AC4, AC5, AC6
- [x] T3 — APIClient (cliente HTTP)
  - `webapp/api_client.py`: único módulo que usa `requests`
  - Contrato:
    - `APIClient.get_posts(page: int, per_page: int) -> dict` — `BackendError`
    - `APIClient.get_post(post_id: int) -> Optional[dict]` — `BackendError`
    - `APIClient.create_post(post: dict) -> dict` — `BackendError`
    - `APIClient.update_post(post_id: int, post: dict) -> bool` — `BackendError`
    - `APIClient.delete_post(post_id: int) -> bool` — `BackendError`
  - Cubre: AC1, AC2, AC3, AC4, AC5
- [x] T4 — Rutas (blueprint)
  - `webapp/routes.py`: `main_bp`
  - Contrato:
    - `GET /`, `GET /post/{id}`, `GET y POST /post/new`, `GET y POST /post/{id}/edit`, `GET y POST /post/{id}/delete`
  - Cubre: AC1, AC2, AC3, AC4, AC5, AC8
- [x] T5 — Templates y estilos (vista)
  - `webapp/templates/base.html`: estructura común
  - `webapp/templates/posts/index.html`: lista
  - `webapp/templates/posts/detail.html`: detalle
  - `webapp/templates/posts/form.html`: crear y editar
  - `webapp/templates/posts/confirm_delete.html`: confirmación
  - `webapp/static/css/style.css`: estilos
  - Contrato: ninguno — se prueban a través de las rutas
  - Cubre: AC1, AC2, AC3, AC4, AC5, AC7, AC8
- [x] T6 — Configuración y application factory (cableado)
  - `webapp/config.py`: valores del entorno
  - `webapp/__init__.py`: `create_app` y páginas de error
  - `main.py`: punto de entrada
  - Contrato:
    - `create_app(config: type[BaseConfig] | None) -> Flask` — `RuntimeError` sin `SECRET_KEY`
  - Cubre: AC7, AC8

## Dependencias e integración

| Elemento | ¿Existe? | Acción |
|---|---|---|
| Backend de posts (`backend/blog_api.py`) | no | crear una versión de demostración, en memoria |

**Historias bloqueantes:** ninguna  
**Librerías nuevas:** `Flask`, `Flask-WTF`, `WTForms`, `requests`
