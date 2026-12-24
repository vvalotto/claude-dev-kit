# Tutorial: Python sin framework — CSV Tool

**Perfil:** `generic-python` · **Nivel:** inicial · **Proyecto terminado:** [`examples/code/csv-tool/`](../../examples/code/csv-tool/)

Este tutorial recorre una historia de usuario completa con `/implement-us`. En cada fase ves qué hace el agente, qué te muestra y qué tenés que decidir. Todo el código que aparece está copiado del proyecto terminado: podés abrirlo, correrlo y compararlo con lo que genere tu sesión, que no va a ser idéntico.

## Contenido

1. [Qué vas a construir](#1-qué-vas-a-construir)
2. [Preparar el proyecto](#2-preparar-el-proyecto)
3. [La historia de usuario](#3-la-historia-de-usuario)
4. [Las 10 fases](#4-las-10-fases)
5. [Probarlo](#5-probarlo)
6. [Verificar la arquitectura](#6-verificar-la-arquitectura)
7. [Para seguir](#7-para-seguir)
8. [Recursos](#8-recursos)

---

## 1. Qué vas a construir

Una herramienta de línea de comandos para archivos CSV, que también se puede usar como biblioteca. Solo necesita la biblioteca estándar de Python.

| Comando | Qué hace |
|---|---|
| `csvtool convert datos.csv datos.json` | Convierte un CSV en JSON |
| `csvtool filter datos.csv ciudad Madrid` | Muestra las filas donde la columna tiene ese valor |
| `csvtool merge a.csv b.csv todo.csv` | Combina dos o más CSV con los mismos encabezados |
| `csvtool stats datos.csv` | Muestra filas, columnas, valores faltantes y promedios |

El código de salida es 0 si salió bien y 1 si hubo un error. Los errores van a la salida de error, con un mensaje claro.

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

---

## 2. Preparar el proyecto

Necesitás Python 3.10 o superior, Git y Claude Code.

```bash
mkdir csv-tool && cd csv-tool
git init
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

Instalá las dependencias del proyecto y de sus pruebas. La lista está en el [`requirements.txt`](../../examples/code/csv-tool/requirements.txt) del ejemplo:

```bash
pip install -r requirements.txt
```

Instalá el kit con el perfil `generic-python`:

```bash
git clone https://github.com/vvalotto/claude-dev-kit.git ~/.claude-dev-kit
python ~/.claude-dev-kit/install/installer.py --profile generic-python --yes
```

El instalador crea la carpeta `.claude/` con los skills, las plantillas, el tracking y el perfil activo.

---

## 3. La historia de usuario

El kit no escribe la historia: parte de una ya especificada. Guardala en `historias-usuario/US-057.md` ([versión completa](../../examples/code/csv-tool/historias-usuario/US-057.md)):

> **Como** data analyst, **quiero** una utilidad CLI para manipular archivos CSV, **para** automatizar tareas de procesamiento de datos.

- **AC1** `csvtool convert` convierte un CSV en JSON
- **AC2** `csvtool filter` muestra las filas donde una columna tiene un valor
- **AC3** `csvtool merge` combina dos o más CSV
- **AC4** `csvtool stats` muestra las estadísticas de un CSV
- **AC5** Un archivo que no existe o no es válido da un mensaje de error claro
- **AC6** `csvtool --help` explica los comandos, con ejemplos
- **AC7** El código de salida es 0 si salió bien y 1 si hubo un error

Los criterios mandan sobre todo lo que sigue. Cada uno tiene que poder comprobarse: si no sabés cómo lo probarías, todavía no está listo.

---

## 4. Las 10 fases

Abrí Claude Code en la carpeta del proyecto y ejecutá:

```bash
/implement-us US-057
```

Al final de cada fase, salvo la 0, el agente te pide una aprobación. Respondés con una de tres palabras: **`aprobar`**, **`ajustar`** con una indicación, o **`rechazar`**. Un "ok" no alcanza para avanzar.

### Fase 0 — Preparación

El agente comprueba que estén las herramientas, lee la historia, detecta el perfil y te pregunta lo que falte, por ejemplo si la historia lleva BDD. Deja el resultado en `docs/plans/US-057-context.md` y empieza a medir el tiempo real.

### Fase 1 — Escenarios BDD

Los criterios se convierten en ejemplos concretos, en `tests/features/`. Este es uno de los 10:

[`tests/features/US-057-csvtool.feature`](../../examples/code/csv-tool/tests/features/US-057-csvtool.feature)

```gherkin
  Scenario: Filter CSV by column value
    When I run "csvtool filter sample1.csv city Madrid"
    Then the command exits with code 0
    And the output contains only the rows where "city" equals "Madrid"
```

**Qué mirar antes de aprobar:** que un ejemplo no pueda pasar por casualidad. "Solo las filas" es más fuerte que "contiene Madrid": también falla si se cuela una fila de más.

### Fase 2 — Plan

El plan queda en `docs/plans/US-057-plan.md`. Dice *qué* se construye: 7 tareas, cada una con sus archivos, su contrato y los criterios que cubre. Un fragmento:

```markdown
- [ ] T2 — Lectura y escritura (archivos)
  - `src/csvtool/csv_files.py`: único módulo que toca el disco
  - `src/csvtool/exceptions.py`: errores del paquete
  - Contrato:
    - `read_csv(path: str) -> CsvData` — `FileAccessError`, `InvalidCsvError`
    - `write_csv(data: CsvData, path: str) -> None` — `FileAccessError`
    - `write_json(data: CsvData, path: str) -> None` — `FileAccessError`
  - Cubre: AC1, AC3, AC5
- [ ] T3 — Filtrado (función pura)
  - `src/csvtool/filtering.py`: filas por valor de columna
  - Contrato:
    - `filter_rows(data: CsvData, column: str, value: str) -> CsvData` — `ColumnNotFoundError`
  - Cubre: AC2
```

**Qué mirar antes de aprobar:** qué funciones tocan archivos. Son solo tres; el resto recibe datos y se prueba sin disco. El [plan completo](../../examples/code/csv-tool/docs/planning/US-057-plan.md) está en el ejemplo.

### Fase 3 — Código, con la prueba primero

Por cada tarea, el agente deriva los casos de prueba del contrato, los escribe, los ve fallar y recién entonces programa. Aprobás componente por componente.

Filtrar no sabe de archivos ni de pantalla:

[`src/csvtool/filtering.py`](../../examples/code/csv-tool/src/csvtool/filtering.py)

```python
def filter_rows(data: CsvData, column: str, value: str) -> CsvData:
    """Keep the rows where the column equals the value.

    Args:
        data: Data to filter; it is not modified.
        column: Column name.
        value: Value to match (case-sensitive).

    Returns:
        New data with the same headers and only the matching rows.

    Raises:
        ColumnNotFoundError: If the column is not in the headers.

    Examples:
        >>> data = CsvData(["city"], [{"city": "Madrid"}, {"city": "Lima"}])
        >>> filter_rows(data, "city", "Lima").rows
        [{'city': 'Lima'}]
    """
    if column not in data.headers:
        raise ColumnNotFoundError(
            f"Column '{column}' not found. Available columns: {', '.join(data.headers)}"
        )
    return CsvData(
        headers=data.headers, rows=[row for row in data.rows if row[column] == value]
    )
```

Los errores del sistema operativo se traducen en el borde. Hacia adentro solo circulan los del paquete:

[`src/csvtool/csv_files.py`](../../examples/code/csv-tool/src/csvtool/csv_files.py)

```python
def write_json(data: CsvData, path: str) -> None:
    """Write the rows as a JSON array of objects.

    Args:
        data: Data to write.
        path: Path of the file; it is overwritten if it exists.

    Raises:
        FileAccessError: If the file cannot be written.
    """
    try:
        with open(path, "w", encoding=ENCODING) as json_file:
            json.dump(data.rows, json_file, indent=2, ensure_ascii=False)
    except OSError as error:
        raise FileAccessError(f"Cannot write {path}: {error.strerror}") from error
```

Y la línea de comandos solo une piezas:

[`src/csvtool/cli.py`](../../examples/code/csv-tool/src/csvtool/cli.py)

```python
def _filter(options: argparse.Namespace) -> None:
    data = csvtool.read_csv(options.input)
    result = csvtool.filter_rows(data, options.column, options.value)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerows(row.values() for row in result.rows)
    print(
        f"Filtered {result.row_count} rows where {options.column}={options.value}",
        file=sys.stderr,
    )
```

### Fase 4 — Tests unitarios

Con el código a la vista, el agente busca lo que el contrato no mostraba: ramas, excepciones y bordes sin cubrir. Con funciones puras no hacen falta dobles: entran datos, salen datos.

[`tests/unit/test_filtering.py`](../../examples/code/csv-tool/tests/unit/test_filtering.py)

```python
@pytest.mark.parametrize(
    ("value", "names"),
    [("Paris", ["Alice", "Bob"]), ("London", ["Carol"]), ("paris", []), ("Par", [])],
)
def test_filter_matches_the_whole_value(people, value, names):
    """The comparison is exact and case-sensitive."""
    result = filter_rows(people, "city", value)

    assert [row["name"] for row in result.rows] == names
    assert result.headers == people.headers
```

[`tests/unit/test_merging.py`](../../examples/code/csv-tool/tests/unit/test_merging.py)

```python
@pytest.mark.parametrize("headers", [["m"], ["n", "m"], []])
def test_merge_needs_the_same_headers(headers):
    """The error says which file is different."""
    with pytest.raises(MergeError, match="File 3 has different headers. Expected: n. Got:"):
        merge([_numbers("1"), _numbers("2"), CsvData(headers)])
```

### Fase 5 — Tests de integración

Los dobles de la fase anterior pueden mentir. Acá se prueba cada conexión entre módulos propios con las piezas reales. Es donde aparecen los archivos de verdad, con lo que un CSV puede traer.

[`tests/integration/test_csv_files_integration.py`](../../examples/code/csv-tool/tests/integration/test_csv_files_integration.py)

```python
def test_written_csv_is_read_back(csv_path):
    """Commas, quotes, line breaks and accents survive."""
    write_csv(DATA, str(csv_path))

    assert read_csv(str(csv_path)) == DATA


def test_short_row_is_completed(csv_path):
    """The values that are not there are empty."""
    csv_path.write_text("a,b\n1\n", encoding="utf-8")

    assert read_csv(str(csv_path)).rows == [{"a": "1", "b": ""}]


def test_long_row_is_rejected(csv_path):
    """A value without a header has no meaning."""
    csv_path.write_text("a,b\n1,2\n1,2,3\n", encoding="utf-8")

    with pytest.raises(InvalidCsvError, match="Row 2 has more values than headers"):
        read_csv(str(csv_path))
```

### Fase 6 — Validación BDD

Los escenarios de la Fase 1 se conectan con el código y se ejecutan. Si alguno falla, el error es del código o del acuerdo; el escenario no se toca para que pase. Cada escenario ejecuta el comando en una carpeta temporal.

[`tests/step_defs/test_csvtool_steps.py`](../../examples/code/csv-tool/tests/step_defs/test_csvtool_steps.py)

```python
@when(parsers.parse('I run "{command_line}"'))
def run_command(command_line, result, capsys):
    """Execute the command and keep its output."""
    try:
        result.exit_code = run(shlex.split(command_line)[1:])
    except SystemExit as exit_:
        result.exit_code = exit_.code
    result.stdout, result.stderr = capsys.readouterr()


@then(parsers.parse('the output contains only the rows where "{column}" equals "{value}"'))
def check_filtered_rows(result, column, value):
    """Neither more nor fewer rows than those of the file."""
    expected = [list(row.values()) for row in read_csv("sample1.csv").rows if row[column] == value]
    assert expected
    assert list(csv.reader(io.StringIO(result.stdout))) == expected
```

El resultado queda en `reports/bdd-results.xml`.

### Fase 7 — Calidad

Se miden solo los archivos del plan, contra los umbrales de tu `pyproject.toml`. El informe es `quality/reports/US-057-quality.json`. En el ejemplo terminado:

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 10.00 | ≥ 8.0 |
| Cobertura, con ramas | 99 % | ≥ 90 % |
| Complejidad ciclomática máxima | 8 | ≤ 10 |
| Índice de mantenibilidad mínimo | 76.9 | ≥ 20 |

### Fase 8 — Documentación

El agente completa las docstrings públicas y actualiza `CHANGELOG.md`, y también `README.md` o el documento de arquitectura si algo de lo que cuentan cambió.

### Fase 9 — Reporte

Un script arma `docs/reports/US-057-report.md` con los hechos: tareas, tests, métricas y tiempo real por fase. El agente agrega el resumen, la deuda técnica, los próximos pasos y las lecciones. Con tu última aprobación se cierra el tracking.

> Los documentos del ejemplo están en `docs/planning/` y `docs/reporting/`, las carpetas de la versión con la que se creó. El kit actual usa `docs/plans/` y `docs/reports/`. El mapa completo de rutas está en [`artifacts.md`](../../skills/implement-us/artifacts.md).

---

## 5. Probarlo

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

```bash
pytest
```

En el ejemplo terminado pasan 56 tests: 20 unitarios, 26 de integración y 10 BDD.

---

## 6. Verificar la arquitectura

Que los tests pasen no garantiza que el código siga la arquitectura. La [guía del perfil](../../skills/implement-us/guides/generic-python.md) trae comandos para comprobarlo. Todos tienen que dar vacío:

```bash
grep -rn "print(" src/csvtool/ --include=*.py | grep -v "cli.py"
grep -rn "import \*" src/csvtool/
grep -rnE "except( Exception)?:\s*(pass)?$" src/csvtool/
grep -L "__all__" src/csvtool/__init__.py
```

---

## 7. Para seguir

- Agregar un comando `sort` que ordene por una columna.
- Permitir otros separadores, como el punto y coma.
- Calcular las estadísticas de las columnas que tienen valores faltantes, que hoy se tratan como no numéricas.

Escribí cada cambio como una historia nueva, con sus criterios, y corré `/implement-us` otra vez.

---

## 8. Recursos

- [Proyecto terminado](../../examples/code/csv-tool/) y su [reporte de validación](../../examples/code/csv-tool/VALIDATION-REPORT.md)
- [Guía de diseño `generic-python`](../../skills/implement-us/guides/generic-python.md)
- [Documentación de `/implement-us`](../skills/implement-us/index.md)
- [Primeros pasos](../user/getting-started.md) e [instalación](../user/installation.md)
- [Decisión de arquitectura del ejemplo](../../examples/code/csv-tool/docs/architecture/ADR-001-csvtool-modular-architecture.md)
- [Python: módulo `csv`](https://docs.python.org/3/library/csv.html) y [`argparse`](https://docs.python.org/3/library/argparse.html)
- [La disposición `src/`](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)
