# Resumen Ejecutivo — CSV Tool

**Objetivo:** mostrar el perfil `generic-python` del Claude Dev Kit en un proyecto completo, que se instala, se ejecuta y se prueba.

## Qué se construyó

Una herramienta con cuatro comandos (`convert`, `filter`, `merge` y `stats`), instalable como paquete y usable como biblioteca, sin dependencias externas.

## Resultado

| Aspecto | Resultado |
|---|---|
| Tests | 56 (20 unitarios, 26 de integración y 10 BDD), todos en verde |
| Cobertura, con ramas | 99 % (umbral: 90 %) |
| Pylint | 10.00/10 (umbral: 8.0) |
| Complejidad ciclomática máxima | 8 (umbral: 10) |
| Controles de la guía del perfil | todos dan vacío |

## Para quién es

Para quien escribe herramientas o bibliotecas en Python sin un framework que le diga dónde poner cada cosa.

El recorrido fase por fase está en el [tutorial](../../../docs/examples/generic-python.md).
