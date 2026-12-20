# Guía de diseño: pyqt-mvc

**Perfil:** `customizations/pyqt-mvc.json` · **Patrón:** MVC + Factory + Coordinator (PyQt6)

> Reglas cortas y verificables. El perfil dice **qué archivos y clases** se crean (`component_structure`); esta guía dice **cómo se relacionan**. Si el `architecture_doc` del proyecto contradice una regla, manda el documento del proyecto.

## Dependencias permitidas

| Componente | Puede importar | No puede importar |
|---|---|---|
| Modelo | `dataclasses`, `typing`, `ModeloBase` (si existe) | `PyQt6`, Vista, Controlador |
| Vista | `PyQt6`, su Modelo (solo para tipar) | Controlador, `app/dominio/`, otros paneles |
| Controlador | su Modelo, su Vista, `app/dominio/`, Coordinator | otros paneles, `PyQt6.QtWidgets` |
| Coordinator | `PyQt6.QtCore` | Vistas, `app/dominio/` |
| `app/dominio/` | lo que necesite, sin Qt | `app/presentacion/` |

## Reglas

1. **El Modelo no conoce Qt.** Es un `@dataclass(frozen=True)` con datos y validación en `__post_init__`; se testea sin `QApplication`.
2. **Estado inmutable.** Un cambio de estado crea un modelo nuevo con `dataclasses.replace()`. El Controlador lo guarda y refresca la Vista.
3. **La Vista no decide.** Emite una señal `{accion}_signal` con la intención del usuario y expone métodos de actualización. No contiene lógica de negocio ni condicionales de dominio.
4. **El Controlador coordina, no calcula.** Conecta las señales de su Vista, delega la lógica de negocio a servicios de `app/dominio/` y actualiza la Vista con el resultado. No construye widgets.
5. **La lógica de negocio vive en `app/dominio/`**, sin imports de Qt, para poder usarla y testearla fuera de la UI.
6. **Los paneles no se conocen entre sí.** La comunicación cruzada va solo por el Coordinator, con señales.
7. **Los paneles se crean solo con la Factory** (`crear_{panel}` en `app/presentacion/factory.py`), que cablea Modelo, Vista y Controlador.
8. **Nada bloqueante en el hilo de UI.** Lo lento (I/O, red, cálculo pesado) corre en un worker o `QThread` y devuelve el resultado por señal.
9. **Todo widget hijo se crea con `parent`**, para que Qt libere su memoria con el panel.

## `ModeloBase`

Si el proyecto ya define `ModeloBase` (buscar `class ModeloBase` en el código), el Modelo hereda de ella e importa desde donde esté definida. Si no existe, el Modelo es un `@dataclass(frozen=True)` sin clase base. No inventes una ruta de importación.

## Anti-patrones

- Lógica de negocio dentro de la Vista o del Controlador.
- Un panel que llama directamente a otro panel.
- `setattr` o mutación sobre el Modelo (rompe `frozen`).
- `time.sleep`, `requests` o consultas a disco en un slot de UI.
- Instanciar `{Nombre}Vista(...)` fuera de la Factory.

## Cómo verificar

```bash
# Regla 1: el Modelo no importa Qt (debe dar vacío)
grep -n "PyQt6" app/presentacion/paneles/{componente}/modelo.py
# Regla 3 y 4: Vista sin Controlador, Controlador sin widgets (deben dar vacío)
grep -n "controlador" app/presentacion/paneles/{componente}/vista.py
grep -n "QtWidgets" app/presentacion/paneles/{componente}/controlador.py
# Regla 5: el dominio no importa Qt ni presentación (debe dar vacío)
grep -rn "PyQt6\|app.presentacion" app/dominio/
```
