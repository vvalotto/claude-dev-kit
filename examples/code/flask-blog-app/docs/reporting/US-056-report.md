# US-056: Aplicación de Blog — Reporte Final

**Perfil:** flask-webapp · **Fecha:** 2026-02-16 (rehecho el 2026-12-24, cuando el proyecto se alineó con la guía de su perfil)

## Resumen

Un blog con lista paginada, detalle, alta, edición y baja con confirmación. La aplicación web es un frontend que consume una API; el proyecto incluye un backend de demostración para que se pueda ejecutar.

Las tareas y sus contratos están en el [plan](../planning/US-056-plan.md).

## Tests

| Suite | Tests |
|---|---|
| Unitarios (`tests/unit/`) | 29 |
| Integración (`tests/integration/`) | 30 |
| BDD (`tests/step_defs/`) | 10 |
| **Total** | **69** |

## Calidad

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 9.70 | ≥ 8.0 |
| Cobertura, con ramas | 100 % | ≥ 90 % |
| Complejidad ciclomática máxima | 4 | ≤ 10 |
| Índice de mantenibilidad mínimo | 48.9 | ≥ 20 |

## Decisiones

- **La aplicación web no guarda datos.** Es lo que pide el perfil `flask-webapp`: un frontend con páginas, sobre una API.
- **El backend de demostración está en el repositorio** para que el ejemplo se pueda ejecutar y probar de verdad. No es parte del perfil: en un proyecto real sería otro servicio.
- **Una falla del backend es una página 503,** con un mensaje para el usuario y el detalle en el log.
- **Eliminar es un formulario,** para que lleve el token CSRF.

## Qué cambió al alinear el proyecto

La primera versión guardaba los posts en memoria, dentro de la aplicación, y no tenía cliente HTTP. Al rehacerla aparecieron tres problemas que los tests anteriores no mostraban:

- **Los escenarios BDD nunca se ejecutaban.** El archivo se llamaba `blog_steps.py` y pytest solo buscaba `test_*.py`. Ahora corren los diez.
- **El contenido de los posts no se escapaba.** Un filtro propio (`nl2br`) marcaba el texto como HTML seguro, así que un post podía ejecutar JavaScript en el navegador de quien lo leyera. Los saltos de línea ahora los resuelve el CSS.
- **El formulario de eliminar no llevaba token CSRF.**

## Próximos pasos

- Buscar posts por título.
- Agregar comentarios.
- Pedir inicio de sesión para escribir.
- Reemplazar el backend de demostración por uno real, por ejemplo hecho con el perfil `flask-rest` o `fastapi-rest`.
