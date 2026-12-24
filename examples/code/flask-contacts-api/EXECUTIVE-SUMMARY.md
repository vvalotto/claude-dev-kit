# Resumen Ejecutivo — API REST de Contactos

**Objetivo:** mostrar el perfil `flask-rest` del Claude Dev Kit en un proyecto completo, que se instala, se ejecuta y se prueba.

## Qué se construyó

Una API con las operaciones sobre contactos, validación en el dominio, errores en JSON y dos almacenamientos intercambiables: memoria y archivo JSON.

## Resultado

| Aspecto | Resultado |
|---|---|
| Tests | 95 (35 unitarios, 50 de integración y 10 BDD), todos en verde |
| Cobertura, con ramas | 100 % (umbral: 90 %) |
| Pylint | 10.00/10 (umbral: 8.0) |
| Complejidad ciclomática máxima | 5 (umbral: 10) |
| Controles de la guía del perfil | todos dan vacío |

## Para quién es

Para quien escribe APIs con Flask y quiere que las reglas del negocio no queden mezcladas con las rutas.

El recorrido fase por fase está en el [tutorial](../../../docs/examples/flask-rest-api-project.md).
