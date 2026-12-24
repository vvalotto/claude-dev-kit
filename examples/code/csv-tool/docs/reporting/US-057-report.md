# US-057: CSV Tool — Reporte Final

**Perfil:** generic-python · **Fecha:** 2026-02-17 (rehecho el 2026-12-24, cuando el proyecto se alineó con la guía de su perfil)

## Resumen

Una herramienta con cuatro comandos (`convert`, `filter`, `merge` y `stats`), instalable como paquete y usable como biblioteca, sin dependencias externas.

Las tareas y sus contratos están en el [plan](../planning/US-057-plan.md).

## Tests

| Suite | Tests |
|---|---|
| Unitarios (`tests/unit/`) | 20 |
| Integración (`tests/integration/`) | 26 |
| BDD (`tests/step_defs/`) | 10 |
| **Total** | **56** |

## Calidad

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 10.00 | ≥ 8.0 |
| Cobertura, con ramas | 99 % | ≥ 90 % |
| Complejidad ciclomática máxima | 8 | ≤ 10 |
| Índice de mantenibilidad mínimo | 76.9 | ≥ 20 |

## Decisiones

- **Archivos en los bordes, funciones puras en el medio.** Las reglas se prueban sin crear archivos.
- **Una API pública.** La línea de comandos es un cliente más: si algo le falta, le falta a todos.
- **Excepciones propias.** Quien usa el paquete captura `CsvToolError`, sin tener que saber qué falló por dentro.
- **Sin dependencias.** `csv`, `json` y `argparse` alcanzan.

## Qué cambió al alinear el proyecto

La primera versión tenía `commands/`, `models/` y `utils/`, y cada comando abría y validaba sus archivos. Al rehacerla se corrigieron errores que aparecían con archivos reales:

- `stats` se cortaba con un `TypeError` si una fila tenía menos valores que encabezados;
- `filter` mostraba mal los valores con comas, porque no los volvía a encerrar entre comillas;
- el escenario BDD del filtro pasaba siempre: su comprobación terminaba en `or exit_code == 0`.

Cambió la API: `convert_csv_to_json`, `filter_csv` y `merge_csv_files`, que recibían rutas, se reemplazaron por `read_csv`, `filter_rows`, `merge`, `write_csv` y `write_json`. Los comandos son los mismos.

## Próximos pasos

- Agregar un comando `sort` que ordene por una columna.
- Permitir otros separadores, como el punto y coma.
- Calcular las estadísticas de las columnas que tienen valores faltantes, que hoy se tratan como no numéricas.
