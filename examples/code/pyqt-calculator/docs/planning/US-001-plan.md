# Plan de Implementación: US-001 - Calculadora Simple

> Reescrito el 2026-12-24, cuando el ejemplo se alineó con la guía de su perfil. Usa el formato vigente de `/implement-us`.

## Información de la Historia

**US:** US-001  
**Título:** Calculadora Simple  
**Prioridad:** Media  
**Puntos:** 3  
**Perfil:** pyqt-mvc  
**Patrón:** MVC + Factory, con la lógica en `app/dominio/`

## Resumen

**Como** usuario de escritorio  
**Quiero** una calculadora con interfaz gráfica  
**Para** realizar operaciones matemáticas básicas

## Trazabilidad

| Criterio | Descripción | Tareas |
|---|---|---|
| AC1 | El display muestra el número actual | T2, T3, T4, T5 |
| AC2 | Los botones 0 a 9 y el punto ingresan números | T1, T3, T4 |
| AC3 | Los botones +, -, * y / eligen la operación | T1, T3, T4 |
| AC4 | El botón = muestra el resultado | T1, T3, T4 |
| AC5 | El botón C limpia | T3, T4 |
| AC6 | Dividir por cero muestra un mensaje de error | T1, T3, T4 |

## Tareas

- [x] T1 — CalculatorService (servicio de dominio)
  - `app/dominio/calculator/service.py`: cómo se escribe un número y cómo se opera
  - Contrato:
    - `CalculatorService.append_digit(number: str, digit: str) -> str`
    - `CalculatorService.calculate(left: str, operation: str, right: str) -> str` — `DivisionByZeroError`
  - Cubre: AC2, AC3, AC4, AC6
- [x] T2 — CalculatorModelo (modelo)
  - `app/presentacion/paneles/calculator/modelo.py`: estado inmutable del panel
  - Contrato: ninguno — solo datos
  - Cubre: AC1
- [x] T3 — CalculatorVista (vista)
  - `app/presentacion/paneles/calculator/vista.py`: display, botones y señales
  - Contrato:
    - `digit_signal(str)`, `operation_signal(str)`, `equals_signal()`, `clear_signal()`
    - `CalculatorVista.update_from_model(modelo: CalculatorModelo) -> None`
    - `CalculatorVista.show_error(message: str) -> None`
  - Cubre: AC1, AC2, AC3, AC4, AC5, AC6
- [x] T4 — CalculatorControlador (controlador)
  - `app/presentacion/paneles/calculator/controlador.py`: une las señales con el servicio
  - Contrato:
    - `CalculatorControlador(modelo, vista, service)` — conecta las cuatro señales
  - Cubre: AC1, AC2, AC3, AC4, AC5, AC6
- [x] T5 — Factory y punto de entrada (cableado)
  - `app/presentacion/factory.py`: crea y conecta el panel
  - `main.py`: abre la ventana
  - Contrato:
    - `crear_calculator(parent: QWidget | None) -> CalculatorControlador`
  - Cubre: AC1

## Dependencias e integración

| Elemento | ¿Existe? | Acción |
|---|---|---|
| Aplicación PyQt6 | no | crear |

**Historias bloqueantes:** ninguna  
**Librerías nuevas:** `PyQt6`
