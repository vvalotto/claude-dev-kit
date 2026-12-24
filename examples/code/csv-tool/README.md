# CSV Tool

Una herramienta de línea de comandos para archivos CSV, que también se puede usar como biblioteca. Solo necesita la biblioteca estándar de Python.

Es el proyecto de ejemplo del perfil `generic-python` de [Claude Dev Kit](../../../README.md).

## Qué hace

| Comando | Qué hace |
|---|---|
| `csvtool convert datos.csv datos.json` | Convierte un CSV en JSON |
| `csvtool filter datos.csv ciudad Madrid` | Muestra las filas donde la columna tiene ese valor |
| `csvtool merge a.csv b.csv todo.csv` | Combina dos o más CSV con los mismos encabezados |
| `csvtool stats datos.csv` | Muestra filas, columnas, valores faltantes y promedios |

El código de salida es 0 si salió bien y 1 si hubo un error. Los errores van a la salida de error, con un mensaje claro.

## Instalación

Requiere Python 3.10 o superior.

```bash
cd examples/code/csv-tool
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

## Uso

Instalá el paquete en modo editable con `pip install -e .` y probá con los archivos de ejemplo:

```bash
csvtool stats tests/fixtures/sample1.csv
# File: tests/fixtures/sample1.csv
# Rows: 5
# Columns: 5 (name, age, city, score, active)
# Numeric columns:
#   age: avg=32.0, min=22.0, max=45.0
#   score: avg=82.34, min=67.2, max=92.0
# Missing values: 0

csvtool filter tests/fixtures/sample1.csv city Barcelona
# María García,34,Barcelona,92.0,true
# Filtered 1 rows where city=Barcelona
```

También desde Python:

```python
import csvtool

data = csvtool.read_csv("tests/fixtures/sample1.csv")
madrid = csvtool.filter_rows(data, "city", "Madrid")
print(csvtool.calculate_stats(madrid).numeric["age"].average)  # 27.0
```

## Estructura

```
pyproject.toml                 # paquete instalable y comando csvtool
src/csvtool/
├── __init__.py                # API pública (__all__)
├── __main__.py                # python -m csvtool
├── cli.py                     # argumentos, salida y código de salida
├── csv_files.py               # único módulo que toca el disco
├── csv_data.py                # CsvData: el contenido de un CSV
├── filtering.py               # funciones puras
├── merging.py
├── stats.py
├── constants.py
└── exceptions.py              # CsvToolError y sus variantes
tests/
├── unit/                      # CsvData, filtrado, combinación y estadísticas
├── integration/               # archivos reales y línea de comandos
├── features/
├── step_defs/
└── fixtures/
```

Leer y escribir archivos está en los bordes (`csv_files.py`). Lo que está en el medio —filtrar, combinar, calcular— son funciones puras: reciben datos y devuelven datos. `cli.py` usa solo lo que el paquete declara en `__all__`, como cualquier otro programa.

## Tests

```bash
pytest                      # todos: 56
pytest tests/unit           # unitarios: 20
pytest tests/integration    # integración: 26
pytest tests/step_defs      # BDD: 10
```

## Calidad

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 10.00 | ≥ 8.0 |
| Cobertura, con ramas | 99 % | ≥ 90 % |
| Complejidad ciclomática máxima | 8 | ≤ 10 |
| Índice de mantenibilidad mínimo | 76.9 | ≥ 20 |

Cómo se midió: [VALIDATION-REPORT.md](VALIDATION-REPORT.md).

## Documentos

- [Historia de usuario](historias-usuario/US-057.md)
- [Plan de implementación](docs/planning/US-057-plan.md)
- [Decisión de arquitectura](docs/architecture/ADR-001-csvtool-modular-architecture.md)
- [Reporte de la historia](docs/reporting/US-057-report.md)
- [Reporte de validación](VALIDATION-REPORT.md)
- [Tutorial](../../../docs/examples/generic-python.md)
- [Guía de diseño del perfil](../../../skills/implement-us/guides/generic-python.md)
