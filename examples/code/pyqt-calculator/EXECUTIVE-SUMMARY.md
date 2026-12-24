# Resumen Ejecutivo — Calculadora PyQt6

**Objetivo:** mostrar el perfil `pyqt-mvc` del Claude Dev Kit en un proyecto completo, que se instala, se ejecuta y se prueba.

## Qué se construyó

Una calculadora con las cuatro operaciones, encadenamiento y manejo de la división por cero. Está separada en un servicio de dominio y un panel MVC creado por una Factory.

## Resultado

| Aspecto | Resultado |
|---|---|
| Tests | 68 (47 unitarios, 15 de integración y 6 BDD), todos en verde |
| Cobertura, con ramas | 100 % (umbral: 90 %) |
| Pylint | 9.92/10 (umbral: 8.0) |
| Complejidad ciclomática máxima | 5 (umbral: 10) |
| Controles de la guía del perfil | todos dan vacío |

## Para quién es

Para quien hace interfaces de escritorio y quiere probarlas sin abrir ventanas ni hacer clic a mano.

El recorrido fase por fase está en el [tutorial](../../../docs/examples/pyqt-project.md).
