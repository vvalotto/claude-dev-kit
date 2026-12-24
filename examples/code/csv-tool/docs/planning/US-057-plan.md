# Plan de Implementación: US-057 - Utilidad CLI de Archivos CSV

> Reescrito el 2026-12-24, cuando el ejemplo se alineó con la guía de su perfil. Usa el formato vigente de `/implement-us`.

## Información de la Historia

**US:** US-057  
**Título:** Utilidad CLI de Archivos CSV  
**Prioridad:** Media  
**Puntos:** 3  
**Perfil:** generic-python  
**Patrón:** Paquete `src/` con API pública y CLI delgada

## Resumen

**Como** data analyst  
**Quiero** una utilidad CLI para manipular archivos CSV  
**Para** automatizar tareas de procesamiento de datos

## Trazabilidad

| Criterio | Descripción | Tareas |
|---|---|---|
| AC1 | `csvtool convert` convierte un CSV en JSON | T1, T2, T6, T7 |
| AC2 | `csvtool filter` muestra las filas donde una columna tiene un valor | T1, T3, T6, T7 |
| AC3 | `csvtool merge` combina dos o más CSV | T1, T2, T4, T6, T7 |
| AC4 | `csvtool stats` muestra las estadísticas de un CSV | T1, T5, T6, T7 |
| AC5 | Un archivo que no existe o no es válido da un mensaje de error claro | T2, T7 |
| AC6 | `csvtool --help` explica los comandos, con ejemplos | T7 |
| AC7 | El código de salida es 0 si salió bien y 1 si hubo un error | T7 |

## Tareas

- [x] T1 — CsvData (modelo)
  - `src/csvtool/csv_data.py`: contenido de un CSV
  - `src/csvtool/constants.py`: extensión, codificación y decimales
  - Contrato:
    - `CsvData(headers: list[str], rows: list[dict[str, str]])`
    - `CsvData.row_count -> int`, `CsvData.column_count -> int`, `CsvData.missing_values -> int`
    - `CsvData.numeric_columns() -> dict[str, list[float]]`
  - Cubre: AC1, AC2, AC3, AC4
- [x] T2 — Lectura y escritura (archivos)
  - `src/csvtool/csv_files.py`: único módulo que toca el disco
  - `src/csvtool/exceptions.py`: errores del paquete
  - Contrato:
    - `read_csv(path: str) -> CsvData` — `FileAccessError`, `InvalidCsvError`
    - `write_csv(data: CsvData, path: str) -> None` — `FileAccessError`
    - `write_json(data: CsvData, path: str) -> None` — `FileAccessError`
  - Cubre: AC1, AC3, AC5
- [x] T3 — Filtrado (función pura)
  - `src/csvtool/filtering.py`: filas por valor de columna
  - Contrato:
    - `filter_rows(data: CsvData, column: str, value: str) -> CsvData` — `ColumnNotFoundError`
  - Cubre: AC2
- [x] T4 — Combinación (función pura)
  - `src/csvtool/merging.py`: varios contenidos en uno
  - Contrato:
    - `merge(parts: Sequence[CsvData]) -> CsvData` — `MergeError`
  - Cubre: AC3
- [x] T5 — Estadísticas (función pura)
  - `src/csvtool/stats.py`: tamaño, faltantes y columnas numéricas
  - Contrato:
    - `calculate_stats(data: CsvData) -> CsvStats`
  - Cubre: AC4
- [x] T6 — API pública (paquete)
  - `src/csvtool/__init__.py`: declara `__all__`
  - Contrato: ninguno — solo exporta
  - Cubre: AC1, AC2, AC3, AC4
- [x] T7 — Línea de comandos (CLI)
  - `src/csvtool/cli.py`: argumentos, salida y código de salida
  - `src/csvtool/__main__.py`: `python -m csvtool`
  - Contrato:
    - `run(args: Sequence[str] | None) -> int` — 0 o 1
  - Cubre: AC1, AC2, AC3, AC4, AC5, AC6, AC7

## Dependencias e integración

| Elemento | ¿Existe? | Acción |
|---|---|---|
| Paquete | no | crear, instalable con `pyproject.toml` |

**Historias bloqueantes:** ninguna  
**Librerías nuevas:** ninguna
