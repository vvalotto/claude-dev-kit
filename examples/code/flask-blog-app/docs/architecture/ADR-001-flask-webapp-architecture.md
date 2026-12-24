# ADR-001: Aplicación web sobre una API (BFF)

**Estado:** aceptado (2026-02-16), revisado el 2026-12-24  
**Historia:** US-056

## Contexto

El perfil `flask-webapp` es para aplicaciones con páginas HTML generadas en el servidor que consumen un backend por HTTP. La primera versión de este ejemplo guardaba los posts en su propia memoria: funcionaba, pero no mostraba lo que el perfil propone ni lo más difícil de ese tipo de aplicación, que es depender de otro servicio.

## Opciones

| Opción | A favor | En contra |
|---|---|---|
| Aplicación con sus propios datos (la versión anterior) | Un solo proceso | No es el caso del perfil |
| SPA (React, Vue) sobre la API | Más interactiva | Otro lenguaje y otra cadena de herramientas |
| **Páginas en el servidor sobre una API (BFF)** | HTML simple, sin JavaScript, y el backend se puede reemplazar | Dos procesos, y hay que manejar las fallas de red |

*BFF* es *backend for frontend*: un servidor que existe para armar las páginas de un frontend.

## Decisión

- `webapp/` arma las páginas con Jinja2 y pide los datos con `APIClient`, el único módulo que usa `requests`.
- Cada pedido tiene un tiempo máximo. Cualquier falla se convierte en `BackendError` y termina en una página 503.
- Todo `POST` pasa por un formulario de Flask-WTF: validación en el servidor y token CSRF.
- `backend/blog_api.py` es una API de demostración en memoria. `webapp/` no la importa.

## Consecuencias

- El backend se cambia con `API_BASE_URL`.
- Las rutas se prueban con un doble de `APIClient`, y el cliente contra el backend de demostración.
- Para usar el ejemplo hay que levantar dos procesos.
- Entre leer un post y guardarlo, otro usuario puede haberlo borrado. Las rutas contemplan ese caso.
