# Tutorial: Aplicación de escritorio con PyQt6 — Calculadora

**Perfil:** `pyqt-mvc` · **Nivel:** inicial · **Proyecto terminado:** [`examples/code/pyqt-calculator/`](../../examples/code/pyqt-calculator/)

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

Una calculadora de escritorio hecha con PyQt6 y el patrón MVC. Las cuentas están en un servicio que no conoce Qt.

- Suma, resta, multiplica y divide, y encadena operaciones: `5 + 3 - 2 =` da `6`.
- Opera en base decimal: `0.1 + 0.2` da `0.3`.
- Dividir por cero muestra un error en el display, y se puede seguir escribiendo.
- `C` empieza de nuevo.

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

---

## 2. Preparar el proyecto

Necesitás Python 3.10 o superior, Git y Claude Code.

```bash
mkdir pyqt-calculator && cd pyqt-calculator
git init
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

Instalá las dependencias del proyecto y de sus pruebas. La lista está en el [`requirements.txt`](../../examples/code/pyqt-calculator/requirements.txt) del ejemplo:

```bash
pip install -r requirements.txt
```

Instalá el kit con el perfil `pyqt-mvc`:

```bash
git clone https://github.com/vvalotto/claude-dev-kit.git ~/.claude-dev-kit
python ~/.claude-dev-kit/install/installer.py --profile pyqt-mvc --yes
```

El instalador crea la carpeta `.claude/` con los skills, las plantillas, el tracking y el perfil activo.

---

## 3. La historia de usuario

El kit no escribe la historia: parte de una ya especificada. Guardala en `historias-usuario/US-001.md` ([versión completa](../../examples/code/pyqt-calculator/historias-usuario/US-001.md)):

> **Como** usuario de escritorio, **quiero** una calculadora con interfaz gráfica, **para** realizar operaciones matemáticas básicas.

- **AC1** El display muestra el número actual
- **AC2** Los botones 0 a 9 y el punto ingresan números
- **AC3** Los botones +, -, * y / eligen la operación
- **AC4** El botón = muestra el resultado
- **AC5** El botón C limpia
- **AC6** Dividir por cero muestra un mensaje de error

Los criterios mandan sobre todo lo que sigue. Cada uno tiene que poder comprobarse: si no sabés cómo lo probarías, todavía no está listo.

---

## 4. Las 10 fases

Abrí Claude Code en la carpeta del proyecto y ejecutá:

```bash
/implement-us US-001
```

Al final de cada fase, salvo la 0, el agente te pide una aprobación. Respondés con una de tres palabras: **`aprobar`**, **`ajustar`** con una indicación, o **`rechazar`**. Un "ok" no alcanza para avanzar.

### Fase 0 — Preparación

El agente comprueba que estén las herramientas, lee la historia, detecta el perfil y te pregunta lo que falte, por ejemplo si la historia lleva BDD. Deja el resultado en `docs/plans/US-001-context.md` y empieza a medir el tiempo real.

### Fase 1 — Escenarios BDD

Los criterios se convierten en ejemplos concretos, en `tests/features/`. Este es uno de los 6:

[`tests/features/US-001-calculator.feature`](../../examples/code/pyqt-calculator/tests/features/US-001-calculator.feature)

```gherkin
  Scenario: División por cero muestra error
    Given el display muestra "0"
    When el usuario ingresa "8"
    And el usuario presiona el botón "/"
    And el usuario ingresa "0"
    And el usuario presiona el botón "="
    Then el display debe mostrar "Error: Cannot divide by zero"
```

**Qué mirar antes de aprobar:** que diga exactamente qué ve el usuario. "Muestra un error" deja abierto dónde y con qué texto; este escenario no.

### Fase 2 — Plan

El plan queda en `docs/plans/US-001-plan.md`. Dice *qué* se construye: 5 tareas, cada una con sus archivos, su contrato y los criterios que cubre. Un fragmento:

```markdown
- [ ] T1 — CalculatorService (servicio de dominio)
  - `app/dominio/calculator/service.py`: cómo se escribe un número y cómo se opera
  - Contrato:
    - `CalculatorService.append_digit(number: str, digit: str) -> str`
    - `CalculatorService.calculate(left: str, operation: str, right: str) -> str` — `DivisionByZeroError`
  - Cubre: AC2, AC3, AC4, AC6
- [ ] T3 — CalculatorVista (vista)
  - `app/presentacion/paneles/calculator/vista.py`: display, botones y señales
  - Contrato:
    - `digit_signal(str)`, `operation_signal(str)`, `equals_signal()`, `clear_signal()`
    - `CalculatorVista.update_from_model(modelo: CalculatorModelo) -> None`
    - `CalculatorVista.show_error(message: str) -> None`
  - Cubre: AC1, AC2, AC3, AC4, AC5, AC6
```

**Qué mirar antes de aprobar:** dónde quedan las cuentas. Van primero y en `app/dominio/`, no en el controlador ni en el modelo. El [plan completo](../../examples/code/pyqt-calculator/docs/planning/US-001-plan.md) está en el ejemplo.

### Fase 3 — Código, con la prueba primero

Por cada tarea, el agente deriva los casos de prueba del contrato, los escribe, los ve fallar y recién entonces programa. Aprobás componente por componente.

El servicio hace las cuentas, sin Qt:

[`app/dominio/calculator/service.py`](../../examples/code/pyqt-calculator/app/dominio/calculator/service.py)

```python
class CalculatorService:
    ...

    def calculate(self, left: str, operation: str, right: str) -> str:
        """Opera dos números en base decimal, así 0.1 + 0.2 da 0.3.

        Args:
            left: Primer operando.
            operation: Una de ``+``, ``-``, ``*``, ``/``.
            right: Segundo operando.

        Returns:
            El resultado, redondeado a los dígitos que entran en el display.

        Raises:
            DivisionByZeroError: Si se divide por cero.
        """
        divisor = Decimal(right)
        if operation == "/" and divisor == 0:
            raise DivisionByZeroError("Cannot divide by zero")
        with localcontext(Context(prec=MAX_DIGITS)):
            return _to_text(_OPERATIONS[operation](Decimal(left), divisor))
```

La vista traduce cada botón a una intención:

[`app/presentacion/paneles/calculator/vista.py`](../../examples/code/pyqt-calculator/app/presentacion/paneles/calculator/vista.py)

```python
class CalculatorVista:
    ...

    def _emit_action(self, label: str) -> None:
        """Traduce el botón presionado a la intención del usuario."""
        if label == "=":
            self.equals_signal.emit()
        elif label == "C":
            self.clear_signal.emit()
        elif label in "+-*/":
            self.operation_signal.emit(label)
        else:
            self.digit_signal.emit(label)
```

El controlador une las dos partes. Si no se puede calcular, le pide a la vista que muestre el error:

[`app/presentacion/paneles/calculator/controlador.py`](../../examples/code/pyqt-calculator/app/presentacion/paneles/calculator/controlador.py)

```python
class CalculatorControlador:
    ...

    def _on_digit(self, digit: str) -> None:
        """Agrega el dígito al número, o empieza uno nuevo."""
        number = "0" if self.modelo.waiting_for_operand else self.modelo.display
        self._update(
            display=self._service.append_digit(number, digit),
            waiting_for_operand=False,
        )

    def _resolve_pending(self) -> bool:
        """Resuelve la operación pendiente, si hay.

        Returns:
            False si no se pudo calcular; el panel queda con el error a la vista.
        """
        if self.modelo.pending_operation is None:
            return True
        try:
            result = self._service.calculate(
                self.modelo.pending_value,
                self.modelo.pending_operation,
                self.modelo.display,
            )
        except DivisionByZeroError as error:
            self._on_clear()
            self.vista.show_error(str(error))
            return False
        self._update(display=result, pending_operation=None, waiting_for_operand=True)
        return True
```

Y la Factory arma el panel:

[`app/presentacion/factory.py`](../../examples/code/pyqt-calculator/app/presentacion/factory.py)

```python
def crear_calculator(parent: QWidget | None = None) -> CalculatorControlador:
    """Crea el panel de la calculadora.

    Args:
        parent: Widget que contiene el panel.

    Returns:
        El controlador, ya conectado. Hay que guardarlo mientras se use el
        panel, que está en ``controlador.vista``.
    """
    return CalculatorControlador(
        CalculatorModelo(), CalculatorVista(parent), CalculatorService()
    )
```

### Fase 4 — Tests unitarios

Con el código a la vista, el agente busca lo que el contrato no mostraba: ramas, excepciones y bordes sin cubrir. El controlador se prueba sin ventanas: la vista y el servicio son dobles, y el test llama a lo que se conectó a cada señal.

[`tests/unit/calculator/test_controlador.py`](../../examples/code/pyqt-calculator/tests/unit/calculator/test_controlador.py)

```python
def _emit(vista, signal, *args):
    """Llama a lo que se conectó a la señal."""
    getattr(vista, signal).connect.call_args.args[0](*args)


def test_second_operation_resolves_the_first(vista, service):
    """En 5 + 3 -, la suma se resuelve antes de restar."""
    controlador = _crear(
        vista, service, display="3", pending_value="5", pending_operation="+"
    )
    service.calculate.return_value = "8"

    _emit(vista, "operation_signal", "-")

    service.calculate.assert_called_once_with("5", "+", "3")
    assert controlador.modelo == CalculatorModelo("8", "8", "-", True)
```

[`tests/unit/dominio/test_service.py`](../../examples/code/pyqt-calculator/tests/unit/dominio/test_service.py)

```python
@pytest.mark.parametrize("left", ["8", "0"])
@pytest.mark.parametrize("zero", ["0", "0.", "0.00"])
def test_divide_by_zero(service, left, zero):
    """Ninguna forma de escribir cero sirve como divisor."""
    with pytest.raises(DivisionByZeroError, match="Cannot divide by zero"):
        service.calculate(left, "/", zero)
```

### Fase 5 — Tests de integración

Los dobles de la fase anterior pueden mentir. Acá se prueba cada conexión entre módulos propios con las piezas reales. Ahora sí, el panel completo. Cada caso es una secuencia de botones y lo que se ve al final:

[`tests/integration/calculator/test_integration.py`](../../examples/code/pyqt-calculator/tests/integration/calculator/test_integration.py)

```python
@pytest.mark.parametrize(
    ("buttons", "display"),
    [
        ("5+3=", "8"),
        ("5+3-2=", "6"),
        ("5+-3=", "2"),
        ("5+3=2", "2"),
        ("5+3=*2=", "16"),
        ("5+=", "10"),
        ("5=", "5"),
        (".1+.2=", "0.3"),
        ("5+.5=", "5.5"),
        ("1.2.3", "1.23"),
        ("9*9C", "0"),
        ("8/0=", "Error: Cannot divide by zero"),
        ("8/0+", "Error: Cannot divide by zero"),
        ("8/0=5+1=", "6"),
    ],
)
def test_sequences(press, buttons, display):
    """Lo que el usuario ve después de cada secuencia de botones."""
    assert press(buttons) == display
```

### Fase 6 — Validación BDD

Los escenarios de la Fase 1 se conectan con el código y se ejecutan. Si alguno falla, el error es del código o del acuerdo; el escenario no se toca para que pase. Los pasos presionan los mismos botones que el usuario.

[`tests/step_defs/test_calculator_steps.py`](../../examples/code/pyqt-calculator/tests/step_defs/test_calculator_steps.py)

```python
@when(parsers.parse('el usuario ingresa "{number}"'))
@when(parsers.parse('el usuario presiona el botón "{number}"'))
def press_buttons(press, number):
    """Presiona los botones."""
    press(number)


@then(parsers.parse('el display debe mostrar "{text}"'))
def check_display(calculator, text):
    """El usuario ve el texto."""
    assert calculator.vista.display.text() == text
```

El resultado queda en `reports/bdd-results.xml`.

### Fase 7 — Calidad

Se miden solo los archivos del plan, contra los umbrales de tu `pyproject.toml`. El informe es `quality/reports/US-001-quality.json`. En el ejemplo terminado:

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 9.92 | ≥ 8.0 |
| Cobertura, con ramas | 100 % | ≥ 90 % |
| Complejidad ciclomática máxima | 5 | ≤ 10 |
| Índice de mantenibilidad mínimo | 73.3 | ≥ 20 |

### Fase 8 — Documentación

El agente completa las docstrings públicas y actualiza `CHANGELOG.md`, y también `README.md` o el documento de arquitectura si algo de lo que cuentan cambió.

### Fase 9 — Reporte

Un script arma `docs/reports/US-001-report.md` con los hechos: tareas, tests, métricas y tiempo real por fase. El agente agrega el resumen, la deuda técnica, los próximos pasos y las lecciones. Con tu última aprobación se cierra el tracking.

> Los documentos del ejemplo están en `docs/planning/` y `docs/reporting/`, las carpetas de la versión con la que se creó. El kit actual usa `docs/plans/` y `docs/reports/`. El mapa completo de rutas está en [`artifacts.md`](../../skills/implement-us/artifacts.md).

---

## 5. Probarlo

```bash
python main.py
```

Los tests no necesitan pantalla: `tests/conftest.py` usa el modo `offscreen` de Qt.

```bash
pytest
```

En el ejemplo terminado pasan 68 tests: 47 unitarios, 15 de integración y 6 BDD.

---

## 6. Verificar la arquitectura

Que los tests pasen no garantiza que el código siga la arquitectura. La [guía del perfil](../../skills/implement-us/guides/pyqt-mvc.md) trae comandos para comprobarlo. Todos tienen que dar vacío:

```bash
grep -n "PyQt6" app/presentacion/paneles/calculator/modelo.py
grep -n "controlador" app/presentacion/paneles/calculator/vista.py
grep -n "QtWidgets" app/presentacion/paneles/calculator/controlador.py
grep -rn --include=*.py "PyQt6\|app.presentacion" app/dominio/
```

---

## 7. Para seguir

- Agregar una tecla para borrar el último dígito.
- Aceptar números desde el teclado.
- Agregar un panel con el historial. Es el momento de sumar un Coordinator: los dos paneles no se pueden conocer entre sí.

Escribí cada cambio como una historia nueva, con sus criterios, y corré `/implement-us` otra vez.

---

## 8. Recursos

- [Proyecto terminado](../../examples/code/pyqt-calculator/) y su [reporte de validación](../../examples/code/pyqt-calculator/VALIDATION-REPORT.md)
- [Guía de diseño `pyqt-mvc`](../../skills/implement-us/guides/pyqt-mvc.md)
- [Documentación de `/implement-us`](../skills/implement-us/index.md)
- [Primeros pasos](../user/getting-started.md) e [instalación](../user/installation.md)
- [PyQt6: señales y slots](https://www.riverbankcomputing.com/static/Docs/PyQt6/signals_slots.html)
- [pytest-qt](https://pytest-qt.readthedocs.io/)
