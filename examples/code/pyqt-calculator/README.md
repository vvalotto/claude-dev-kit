# Calculadora PyQt6

Una calculadora de escritorio hecha con PyQt6 y el patrón MVC. Las cuentas están en un servicio que no conoce Qt.

Es el proyecto de ejemplo del perfil `pyqt-mvc` de [Claude Dev Kit](../../../README.md).

## Qué hace

- Suma, resta, multiplica y divide, y encadena operaciones: `5 + 3 - 2 =` da `6`.
- Opera en base decimal: `0.1 + 0.2` da `0.3`.
- Dividir por cero muestra un error en el display, y se puede seguir escribiendo.
- `C` empieza de nuevo.

## Instalación

Requiere Python 3.10 o superior.

```bash
cd examples/code/pyqt-calculator
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

Los tests no necesitan pantalla: `tests/conftest.py` usa el modo `offscreen` de Qt.

## Estructura

```
main.py                            # abre la ventana
app/
├── dominio/calculator/
│   └── service.py                 # cómo se escribe un número y cómo se opera
└── presentacion/
    ├── factory.py                 # crear_calculator(): une las piezas
    └── paneles/calculator/
        ├── modelo.py              # estado del panel, inmutable
        ├── vista.py               # display, botones y señales
        └── controlador.py         # señales → servicio → vista
tests/
├── unit/dominio/                  # el servicio, sin Qt
├── unit/calculator/               # modelo, vista y controlador, por separado
├── integration/calculator/        # el panel completo, desde los botones
├── features/
└── step_defs/
```

Cada pieza tiene un límite. La **Vista** no decide: emite una señal con lo que el usuario quiso hacer (`digit_signal`, `operation_signal`, `equals_signal`, `clear_signal`). El **Controlador** no calcula: le pide el resultado al servicio. El **Modelo** no cambia: cada paso crea uno nuevo. Y la **Factory** es el único lugar que las conecta. No hay Coordinator porque hay un solo panel.

## Tests

```bash
pytest                      # todos: 68
pytest tests/unit           # unitarios: 47
pytest tests/integration    # integración: 15
pytest tests/step_defs      # BDD: 6
```

## Calidad

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 9.92 | ≥ 8.0 |
| Cobertura, con ramas | 100 % | ≥ 90 % |
| Complejidad ciclomática máxima | 5 | ≤ 10 |
| Índice de mantenibilidad mínimo | 73.3 | ≥ 20 |

Cómo se midió: [VALIDATION-REPORT.md](VALIDATION-REPORT.md).

## Documentos

- [Historia de usuario](historias-usuario/US-001.md)
- [Plan de implementación](docs/planning/US-001-plan.md)
- [Reporte de validación](VALIDATION-REPORT.md)
- [Tutorial](../../../docs/examples/pyqt-project.md)
- [Guía de diseño del perfil](../../../skills/implement-us/guides/pyqt-mvc.md)
