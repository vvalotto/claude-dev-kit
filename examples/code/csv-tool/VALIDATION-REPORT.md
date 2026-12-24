# Reporte de Validación — CSV Tool

**Fecha:** 2026-12-24 · **Perfil:** `generic-python` · **Historia:** US-057

Todo lo que sigue se puede repetir con los comandos que se indican, desde la carpeta del proyecto. Las pruebas se corrieron con Python 3.10 y 3.13.

## Tests

```bash
pytest
```

| Suite | Tests |
|---|---|
| Unitarios (`tests/unit/`) | 20 |
| Integración (`tests/integration/`) | 26 |
| BDD (`tests/step_defs/`) | 10 |
| **Total** | **56** |

- **Unitarios:** las funciones puras y `CsvData`, sin tocar el disco.
- **Integración:** lectura y escritura con archivos reales (acentos, comillas, filas cortas y largas, archivos binarios) y la línea de comandos completa.
- **BDD:** los escenarios de `tests/features/US-057-csvtool.feature`.

La cobertura no llega a 100 % por `__main__.py`: un test lo ejecuta, pero en otro proceso, y ahí no se mide.

## Calidad

```bash
pytest --cov=csvtool --cov-branch
pylint src/csvtool
radon cc src/ -a
radon mi src/ -s
```

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 10.00 | ≥ 8.0 |
| Cobertura, con ramas | 99 % | ≥ 90 % |
| Complejidad ciclomática máxima | 8 | ≤ 10 |
| Índice de mantenibilidad mínimo | 76.9 | ≥ 20 |

Pylint no deja avisos.

## Controles de la guía

Los comandos de "Cómo verificar" de la [guía `generic-python`](../../../skills/implement-us/guides/generic-python.md) dan vacío, como se espera:

```bash
grep -rn "print(" src/csvtool/ --include=*.py | grep -v "cli.py"
grep -rn "import \*" src/csvtool/
grep -rnE "except( Exception)?:\s*(pass)?$" src/csvtool/
grep -L "__all__" src/csvtool/__init__.py
```

## Prueba manual

Se instaló el paquete en un entorno virtual nuevo y se ejecutó `csvtool filter` desde la terminal.

## Estado

**Aprobado.** El proyecto cumple los umbrales de calidad y la guía de su perfil.
