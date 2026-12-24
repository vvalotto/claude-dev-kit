# US-055: API REST de Contactos — Reporte Final

**Perfil:** flask-rest · **Fecha:** 2026-02-16 (rehecho el 2026-12-24, cuando el proyecto se alineó con la guía de su perfil)

## Resumen

Una API con las operaciones sobre contactos, validación en el dominio, errores en JSON y dos almacenamientos intercambiables: memoria y archivo JSON.

Las tareas y sus contratos están en el [plan](../planning/US-055-plan.md).

## Tests

| Suite | Tests |
|---|---|
| Unitarios (`tests/unit/`) | 35 |
| Integración (`tests/integration/`) | 50 |
| BDD (`tests/step_defs/`) | 10 |
| **Total** | **95** |

## Calidad

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 10.00 | ≥ 8.0 |
| Cobertura, con ramas | 100 % | ≥ 90 % |
| Complejidad ciclomática máxima | 5 | ≤ 10 |
| Índice de mantenibilidad mínimo | 55.6 | ≥ 20 |

## Decisiones

- **La validación vive en `Contact`.** Antes estaba en el servicio, y se podía crear un contacto inválido por otro camino.
- **`PUT` reemplaza y `PATCH` modifica.** Antes `PUT` aceptaba datos parciales, que es lo que hace `PATCH`.
- **Dos repositorios.** Con uno solo, la interfaz sería una promesa sin probar.
- **Todo error es JSON,** también los que genera Flask, como un cuerpo mal formado o una ruta que no existe.

## Qué cambió al alinear el proyecto

La primera versión tenía `models/`, `routes/`, `services/` y un diccionario global en `database.py`. No cumplía la guía: el servicio usaba el almacenamiento directamente. Al rehacerla:

- las rutas pasaron de `/contacts` a `/api/contacts`;
- desapareció el estado global: cada aplicación tiene su repositorio;
- los pasos BDD, que estaban duplicados en dos archivos, quedaron en uno.

## Próximos pasos

- Buscar contactos por nombre.
- Rechazar dos contactos con el mismo email.
- Agregar un repositorio sobre SQLite. Si las capas están bien separadas, solo se tocan `app/datos/` y `app/__init__.py`.
