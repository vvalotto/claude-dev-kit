# Resumen Ejecutivo — API de Tareas (TODO)

**Objetivo:** mostrar el perfil `fastapi-rest` del Claude Dev Kit en un proyecto completo, que se instala, se ejecuta y se prueba.

## Qué se construyó

Una API con las cinco operaciones sobre tareas, paginación, persistencia en SQLite y migraciones. Está separada en router, servicio y repositorio, conectados por inyección de dependencias.

## Resultado

| Aspecto | Resultado |
|---|---|
| Tests | 49 (18 unitarios, 25 de integración y 6 BDD), todos en verde |
| Cobertura, con ramas | 100 % (umbral: 90 %) |
| Pylint | 9.79/10 (umbral: 8.0) |
| Complejidad ciclomática máxima | 2 (umbral: 10) |
| Controles de la guía del perfil | todos dan vacío |

## Para quién es

Para quien arranca una API con FastAPI y quiere ver, en un caso chico, dónde va cada cosa: la validación, la regla de negocio, la consulta y la transacción.

El recorrido fase por fase está en el [tutorial](../../../docs/examples/fastapi-project.md).
