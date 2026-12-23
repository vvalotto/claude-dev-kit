# Fase 6: Validación BDD

**Objetivo:** Implementar los steps de los escenarios aprobados en la Fase 1 y verificar, de forma mecánica, que **todos** se ejecutan y pasan.

> **📌 Instrucción de ejecución:** Seguir este archivo de arriba a abajo, en el orden en que aparecen los pasos. No saltar ni reordenar.

**Principios**

- BDD verifica el comportamiento **desde el punto de vista del usuario**, entrando por el **punto de entrada público** del sistema (UI, API o fachada). La Fase 5 verifica el uso entre módulos; esta, el comportamiento que prometen los criterios de aceptación.
- Los módulos propios son reales; solo se sustituye el borde externo (red, terceros, reloj). Los `Then` verifican resultados **observables** en el punto de entrada, nunca atributos internos de las clases.
- Un escenario que pytest nunca ejecutó no falla: no aparece. Por eso el cierre de la fase es un cruce mecánico entre el `.feature` y el JUnit, no la lectura del resumen de pytest.

---

## Paso 1 🔴 — Verificar precondiciones

```bash
python .claude/scripts/validate-setup.py --context {US_ID}
```

Leé `bdd` de `docs/plans/{US_ID}-context.md`:

- `bdd: false` → esta fase **no aplica**. No ejecutes ningún otro paso y devolvé el control al orquestador (`skill.md`).
- `bdd: true` → seguí.

Si `docs/plans/{US_ID}-test-design.md` tiene la sección `## Verificación manual`, anotá los números de esos criterios como `{MANUAL}` (por ejemplo `3,5`). Si no existe la sección, `{MANUAL}` queda vacío y omitís `--manual` en los comandos siguientes.

```bash
python .claude/scripts/validate-setup.py --plan {US_ID} --criteria {M} --complete
python .claude/scripts/validate-setup.py --feature {US_ID} --criteria {M} --manual {MANUAL}
pytest -q
```

`{M}` es la cantidad de criterios de aceptación de la HU. Si alguno falla, **no avances**: volvé a la fase que corresponda.

---

## Paso 2 🔴 — Iniciar tracking

```bash
python .claude/tracking/tracker_cli.py start-phase 6 "Validación BDD"
```

---

## Paso 3 — Cargar la configuración

Leé:

1. `bdd_config` del perfil (`.claude/skills/implement-us/customizations/{profile}.json`). Toda clave que el perfil no defina se toma del `bdd_config` de `.claude/skills/implement-us/config.json`.
2. El template de steps que indica `bdd_config.steps_template` (ruta relativa a `.claude/`): es la **estructura de referencia**; no lo copies literal.
3. La guía de diseño del perfil (`design_guide`): punto de entrada público, clases base del proyecto.
4. El `.feature` `tests/features/{US_ID}-{slug}.feature`: sus escenarios y su redacción exacta.

---

## Paso 4 — Implementar los steps

Escribí `tests/step_defs/test_{slug}_steps.py` con:

```python
from pytest_bdd import scenarios, given, when, then, parsers

scenarios('../features/{US_ID}-{slug}.feature')
```

`scenarios(...)` enlaza **todos** los escenarios del archivo; no uses un `@scenario` por escenario, porque un escenario nuevo o renombrado quedaría sin enlazar sin avisar.

Reglas:

- Cada step coincide con la redacción exacta del `.feature`. Los pasos repetidos entre escenarios se reutilizan; los compartidos entre features van en `tests/step_defs/conftest.py`.
- `Given` prepara el estado por el punto de entrada o con fixtures; `When` ejecuta la acción del usuario; `Then` verifica lo que el usuario puede observar (texto en pantalla, código HTTP y cuerpo, archivo producido).
- El estado compartido entre steps vive en una fixture `context`; los escenarios son independientes entre sí.
- Qt en modo offscreen (`QT_QPA_PLATFORM=offscreen`); las esperas se hacen con `qtbot.waitSignal`, nunca con `sleep`.
- Los criterios de `{MANUAL}` no tienen escenario: no los implementes acá.

---

## Paso 5 🔴 — Ejecutar

```bash
pytest tests/step_defs/ -q --junit-xml=reports/bdd-results.xml
pytest -q
```

La segunda corrida confirma que BDD no rompió las fases anteriores.

---

## Paso 6 🔴 — Cruzar el feature con los resultados

```bash
python .claude/scripts/validate-setup.py --bdd-results {US_ID} --criteria {M} --manual {MANUAL}
```

Comprueba que:

- cada `Scenario:` del `.feature` aparece ejecutado en el JUnit (un escenario ausente significa que no se enlazó o no corrió);
- ninguno falló, dio error ni quedó saltado;
- cada `AC1…AC{M}` (salvo los de `{MANUAL}`) tiene al menos un escenario pasando.

Si falla, seguí con el Paso 7. No avances hasta que pase.

---

## Paso 7 — Diagnosticar fallos

Leé el mensaje completo del escenario fallido y ubicá el origen:

- **La implementación no cumple el escenario** → reabrí la tarea (`- [ ] T{n}`) y volvé a la Fase 3.
- **El step está mal escrito** (redacción que no coincide, fixture incorrecta) → corregilo acá.
- **El escenario está mal redactado o es ambiguo** → proponele el cambio al usuario. Cualquier modificación del `.feature` debe volver a pasar `validate-setup.py --feature {US_ID} --criteria {M} --manual {MANUAL}` y contar con su **[aprobar]**. Si el cambio toca la lógica de la HU, volvé a la Fase 1.

Repetí los Pasos 5 y 6. Si tras 2 intentos de corrección sigue fallando, informá al usuario antes de continuar.

---

## Paso 8 🔴 — STOP — Presentar y obtener aprobación

Presentá al usuario:

- la tabla `ACn → escenario → resultado`, tomada del JUnit;
- los criterios de verificación manual (`{MANUAL}`) con el procedimiento de `## Verificación manual`, para que los confirme;
- el resultado de `pytest -q`.

Pedí una de estas tres respuestas (vocabulario común, ver `conventions.md`):

- **[aprobar]** — se avanza; si hay criterios manuales, incluye su confirmación.
- **[ajustar {indicación}]** — modificá, repetí los Pasos 5 y 6 y volvé a presentar.
- **[rechazar]** — preguntá el motivo y volvé al Paso 4, o a la Fase 3 si el problema está en la implementación.

Cualquier otra respuesta no se interpreta: preguntá cuál de las tres opciones corresponde. Solo **[aprobar]** avanza.

---

## ✅ Checklist de Salida

- [ ] `validate-setup.py --bdd-results {US_ID} --criteria {M}` pasó sin errores.
- [ ] `pytest -q` pasa completo.
- [ ] Los steps entran por el punto de entrada público y verifican resultados observables.
- [ ] Los criterios de verificación manual fueron confirmados por el usuario (si hay).
- [ ] El usuario respondió **[aprobar]**.

Si algún ítem queda sin marcar, no cierres la fase.

---

## Paso 9 🔴 — Cerrar tracking

```bash
python .claude/tracking/tracker_cli.py end-phase 6
```

Informá en una línea: `✅ Fase 6 completa: {N} escenarios pasando para {M} criterios`. Devolvé el control al orquestador (`skill.md`), que decide la próxima fase.

---

**Fase anterior:** [Fase 5: Tests de Integración](./phase-5-integration-tests.md)
**Siguiente fase:** [Fase 7: Quality Gates](./phase-7-quality-gates.md)
