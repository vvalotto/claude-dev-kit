# Fase 3: Implementación Guiada por Tareas

**Objetivo:** Implementar el plan aprobado en la Fase 2, una tarea por vez, con los tests de caja negra escritos **antes** del código y con la aprobación del usuario en cada tarea.

> **📌 Instrucción de ejecución:** Seguir este archivo de arriba a abajo, en el orden en que aparecen los pasos. No saltar ni reordenar.

**Principios**

- El **plan** define *qué* se implementa (tareas, archivos y contrato); el **perfil** y su guía de diseño definen *cómo*. Esta fase no decide estructura: la ejecuta.
- Los tests de **caja negra** se diseñan a partir del contrato y se escriben antes de implementar, para que el código no pueda moldear los tests. Los de **caja blanca** (ramas, excepciones) se completan en la Fase 4, cuando existe el código.
- Un test unitario prueba una función o método de forma aislada: toda colaboración externa (repositorio, servicio, cliente, sesión de DB, widget, reloj, archivo) se reemplaza por un doble. Lo que necesita algo real es de la Fase 5.

---

## Paso 1 🔴 — Verificar precondiciones

```bash
python .claude/scripts/validate-setup.py --context {US_ID}
python .claude/scripts/validate-setup.py --plan {US_ID} --criteria {M}
```

`{M}` es la cantidad de criterios de aceptación de la HU. Si alguno falla, **no avances**: completá la fase correspondiente (0 o 2) primero.

---

## Paso 2 — Cargar el contexto de implementación

Leé, en este orden:

1. `docs/plans/{US_ID}-context.md`: `profile`, `architecture_doc`, `architecture_match`, `bdd`.
2. `docs/plans/{US_ID}-plan.md` completo. El estado del plan se toma siempre del archivo, nunca de la memoria de la conversación.
3. El perfil `.claude/skills/implement-us/customizations/{profile}.json`: `component_structure` (rutas y archivos), `test_framework_config` (runner, fixtures, markers, estructura de tests; en perfiles BC-first, `test_files` de `component_structure`) y `design_guide`.
4. La guía de diseño que indica `design_guide` (`.claude/skills/implement-us/guides/{profile}.md`): reglas de dependencias, clases base y anti-patrones.
5. Si `architecture_doc` no es `none`, el documento de arquitectura del proyecto.

**Precedencia ante conflictos:** `architecture_doc` del proyecto > perfil y su guía > código existente (que sirve solo como referencia de estilo). Si dos fuentes se contradicen, aplicá la de mayor precedencia y mencionalo al usuario al presentar la tarea.

---

## Paso 3 🔴 — Iniciar tracking y decidir desde dónde se retoma

```bash
python .claude/tracking/tracker_cli.py start-phase 3 "Implementación Guiada por Tareas"
```

Buscá en el plan la primera tarea con `- [ ]`:

- Si no hay ninguna marcada `[x]`: la fase empieza en `T1`.
- Si hay tareas `[x]`: la fase se retoma. Informá `Retomo en T{n}; T1…T{n-1} ya están implementadas` y continuá desde `T{n}`.
- Si todas están `[x]`: pasá directo al Paso 5.

No rehagas tareas marcadas `[x]`.

---

## Paso 4 — Ciclo por tarea

Repetí para cada tarea `T{n}` pendiente, en el orden del plan (ya está ordenado por dependencia; en perfiles BC-first, siguiendo `implementation_order`). Una tarea solo requiere que lo anterior exista e importe.

### 4.1 🔴 Iniciar tracking de la tarea

```bash
python .claude/tracking/tracker_cli.py start-task T{n} "{nombre del componente}" {tipo}
```

`{nombre}` y `{tipo}` salen del título de la tarea en el plan: `- [ ] T{n} — {nombre} ({tipo})`. No se informan estimaciones de tiempo.

Si la tarea declara `Contrato: ninguno — {motivo}` (cableado, templates, CSS, JavaScript), no tiene API que testear de forma aislada: saltá los pasos 4.3 a 4.5, hacé 4.2 como implementación directa y seguí en el 4.6. Su verificación llega en las Fases 5 y 6.

### 4.2 Crear el esqueleto desde el contrato

Creá los archivos de la tarea con las firmas exactas del `Contrato:`, con tipos y docstring, y el cuerpo `raise NotImplementedError`. Respetá las rutas del plan, las reglas de la guía de diseño (dirección de dependencias, clases base **del proyecto** si existen; no inventes rutas de import) y las convenciones del código existente.

Si el subitem es de **modificar** (archivo compartido que ya existe), agregá solo lo mínimo y conservá el resto. No sobrescribas el archivo.

Verificá que el esqueleto importa:

```bash
python -m py_compile {ruta/archivo.py}
python -c "import {modulo.con.puntos}"
```

### 4.3 Diseñar los casos de caja negra

Para cada método o función **no trivial** del contrato, escribí su fila en `docs/plans/{US_ID}-test-design.md` (una sección `## T{n} — {nombre}` por tarea). Se diseña **solo desde el contrato**: criterios de aceptación, firma, tipos, docstring y excepciones declaradas. No mires ni escribas cuerpos todavía.

| Método | Particiones de equivalencia | Valores límite | Dobles |
|---|---|---|---|
| `Clase.metodo(p1, p2)` | p1: válida (…), inválida (…); p2: … | p1: -1, 0, 1, … | repo, reloj |

- **Particiones:** para cada parámetro, las clases válidas e inválidas, con al menos un valor representativo por clase.
- **Valores límite:** solo si el dominio de entrada es ordenado y tiene bordes (números, longitudes, fechas, tamaños de colección): el borde y su vecino a cada lado. Para booleanos, enums o tipos categóricos escribí `n/a — {motivo}`.
- **Triviales:** un getter, un `__init__` que solo asigna o una delegación pura no tienen dominio ni ramas. Escribí `trivial — {motivo}` y no les diseñes casos.
- **Dobles:** qué colaboradores se reemplazan.

### 4.4 🔴 Escribir los tests y verlos fallar (rojo)

Escribí los tests de la tabla en el layout del perfil (`tests/unit/…`), usando `.claude/templates/testing/test-unit.py.tpl` y las fixtures de `tests/conftest.py`:

- un test por partición y por límite; `pytest.mark.parametrize` con `ids` que nombren la partición (`"edad_menor_18"`, `"limite_inferior"`);
- un comportamiento por test, con estructura preparar, ejecutar, verificar;
- dobles en las fronteras (`unittest.mock` o `monkeypatch`); sin DB, red ni loop de eventos reales;
- aserciones sobre el resultado o sobre interacciones que forman parte del contrato; nunca sobre atributos privados ni sobre el orden de llamadas internas.

Corrélos:

```bash
pytest {tests de la tarea} -q
```

Todos deben fallar por `NotImplementedError`. Si fallan por otro motivo (`ImportError`, fixture inexistente, error de sintaxis), corregí el test y repetí. Un test que pasa contra el esqueleto está mal: no verifica nada.

### 4.5 Implementar hasta verde

Implementá los cuerpos hasta que los tests de la tarea pasen:

```bash
pytest {tests de la tarea} -q
```

**Los tests de caja negra no se modifican para hacerlos pasar.** Si un test parece incorrecto o el contrato resulta ambiguo, detenete e informá al usuario. Si el problema es del contrato, volvé a la Fase 2.

**Si aparece algo que el plan no prevé** (un componente, archivo o dependencia nueva, una firma que no está en el contrato): detenete, no lo improvises. Informá al usuario y volvé a la Fase 2; luego retomá acá.

### 4.6 🔴 Verificar imports

Para cada archivo Python de la tarea:

```bash
python -m py_compile {ruta/archivo.py}
python -c "import {modulo.con.puntos}"
```

Los archivos que no son Python (templates, CSS, JavaScript) se revisan solo por lectura.

### 4.7 🔴 STOP — Presentar la tarea y obtener aprobación

Mostrá al usuario:

```
📋 T{n}/{TOTAL} — {nombre} ({tipo})
Cubre: {ACn, ...}

📄 Archivos:
- {ruta1}  (crear | modificar)
- {ruta2}  (crear | modificar)
- {tests}  (crear)

🧪 Casos de caja negra: {tabla de la tarea}
✔ Tests de la tarea: {N} pasan  ·  imports: ok

✏️ Contenido de cada archivo (o diff si es modificar)
```

Pedí una de estas tres respuestas (vocabulario común, ver `conventions.md`):

- **[aprobar]** — se cierra la tarea.
- **[ajustar {indicación}]** — modificá, repetí el 4.5 y el 4.6, y volvé a presentar.
- **[rechazar]** — preguntá el motivo y rehacé la tarea desde el 4.2, o volvé a la Fase 2 si el problema está en el plan o el contrato. Una tarea no se omite en silencio: solo se salta si el plan la marca explícitamente como **[saltar]**.

Cualquier otra respuesta no se interpreta: preguntá cuál de las tres opciones corresponde. Solo **[aprobar]** avanza.

### 4.8 🔴 Cerrar la tarea

```bash
python .claude/tracking/tracker_cli.py end-task T{n} {archivo principal}
```

`{archivo principal}` es el archivo más representativo de la tarea (el tracker registra uno solo). Si la tarea no crea archivos, omitilo.

Luego marcá `- [x] T{n}` en `docs/plans/{US_ID}-plan.md` (solo el checkbox de la tarea; los subitems no llevan checkbox). El plan en disco queda como fuente de verdad para retomar.

Pasá a la siguiente tarea pendiente.

---

## Paso 5 🔴 — Validar que el plan quedó implementado

```bash
python .claude/scripts/validate-setup.py --plan {US_ID} --criteria {M} --complete
pytest tests/unit/ -q
```

El primero comprueba que todas las tareas están `[x]` y que cada archivo listado en el plan existe. El segundo, que todos los tests unitarios escritos hasta ahora pasan. Si alguno falla, volvé al Paso 4 con la tarea indicada. No avances hasta que ambos pasen.

---

## ✅ Checklist de Salida

- [ ] `validate-setup.py --plan {US_ID} --criteria {M} --complete` pasó sin errores.
- [ ] `pytest tests/unit/ -q` pasa completo.
- [ ] Cada tarea con contrato tiene su sección en `docs/plans/{US_ID}-test-design.md`.
- [ ] Cada tarea fue aprobada por el usuario con **[aprobar]**.
- [ ] Ningún archivo fuera del plan fue creado o modificado.

Si algún ítem queda sin marcar, no cierres la fase.

---

## Paso 6 🔴 — Cerrar tracking

```bash
python .claude/tracking/tracker_cli.py end-phase 3
```

Informá en una línea: `✅ Fase 3 completa: {N} tareas implementadas`. Devolvé el control al orquestador (`skill.md`), que decide la próxima fase.

---

**Fase anterior:** [Fase 2: Generación del Plan de Implementación](./phase-2-planning.md)
**Siguiente fase:** [Fase 4: Tests Unitarios](./phase-4-unit-tests.md)
