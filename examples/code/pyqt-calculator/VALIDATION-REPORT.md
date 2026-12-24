# Reporte de Validación — Calculadora PyQt6

**Fecha:** 2026-12-24 · **Perfil:** `pyqt-mvc` · **Historia:** US-001

Todo lo que sigue se puede repetir con los comandos que se indican, desde la carpeta del proyecto. Las pruebas se corrieron con Python 3.10 y 3.13.

## Tests

```bash
pytest
```

| Suite | Tests |
|---|---|
| Unitarios (`tests/unit/`) | 47 |
| Integración (`tests/integration/`) | 15 |
| BDD (`tests/step_defs/`) | 6 |
| **Total** | **68** |

- **Unitarios:** el servicio, el modelo, la vista sola con `pytest-qt`, y el controlador con dobles de la vista y el servicio.
- **Integración:** el panel completo, con secuencias de botones y lo que muestra el display.
- **BDD:** los escenarios de `tests/features/US-001-calculator.feature`.

## Calidad

```bash
pytest --cov=app --cov-branch
pylint --extension-pkg-allow-list=PyQt6 app
radon cc app/ -a
radon mi app/ -s
```

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 9.92 | ≥ 8.0 |
| Cobertura, con ramas | 100 % | ≥ 90 % |
| Complejidad ciclomática máxima | 5 | ≤ 10 |
| Índice de mantenibilidad mínimo | 73.3 | ≥ 20 |

Pylint deja un aviso que no se corrige: `too-few-public-methods` en el controlador, que no expone métodos porque trabaja solo a través de señales.

## Controles de la guía

Los comandos de "Cómo verificar" de la [guía `pyqt-mvc`](../../../skills/implement-us/guides/pyqt-mvc.md) dan vacío, como se espera:

```bash
grep -n "PyQt6" app/presentacion/paneles/calculator/modelo.py
grep -n "controlador" app/presentacion/paneles/calculator/vista.py
grep -n "QtWidgets" app/presentacion/paneles/calculator/controlador.py
grep -rn --include=*.py "PyQt6\|app.presentacion" app/dominio/
```

## Prueba manual

Se ejecutó `python main.py` en modo `offscreen` y se revisó una captura del panel después de dividir por cero.

## Estado

**Aprobado.** El proyecto cumple los umbrales de calidad y la guía de su perfil.
