# Fase 3: Implementación Guiada por Tareas

**Objetivo:** Implementar el plan aprobado en la Fase 2, una tarea por vez, con revisión y aprobación del usuario en cada una.

> **📌 Instrucción de ejecución:** Seguir este archivo de arriba a abajo, en el orden en que aparecen los pasos. No saltar ni reordenar.

**Principio:** el **plan** define *qué* se implementa (tareas, componentes, archivos); el **perfil** y su guía de diseño definen *cómo*. Esta fase no decide estructura: la ejecuta.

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
3. El perfil `.claude/skills/implement-us/customizations/{profile}.json`: `component_structure` (rutas y archivos) y `design_guide`.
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

Repetí para cada tarea `T{n}` pendiente, en el orden del plan. Las tareas del plan están ordenadas por dependencia (en perfiles BC-first, siguiendo `implementation_order`): no cambies el orden. Una tarea solo requiere que lo anterior exista e importe; los tests vienen en las Fases 4 a 6.

### 4.1 🔴 Iniciar tracking de la tarea

```bash
python .claude/tracking/tracker_cli.py start-task T{n} "{nombre del componente}" {tipo}
```

`{nombre}` y `{tipo}` salen del título de la tarea en el plan: `- [ ] T{n} — {nombre} ({tipo})`. No se informan estimaciones de tiempo.

### 4.2 Implementar el componente completo

Escribí **todos los archivos** de la tarea (los subitems del plan), respetando:

- las rutas exactas del plan, que provienen de `component_structure`;
- las reglas de la guía de diseño: dirección de dependencias, clases base del proyecto (si existen, usalas; no inventes rutas de import) y anti-patrones;
- las convenciones de código existentes (docstrings, nombres, tipado), tomándolas del código del proyecto.

Si el subitem es de **modificar** (archivo compartido que ya existe), editá lo mínimo y conservá el resto. No sobrescribas el archivo.

**Si aparece algo que el plan no prevé** (un componente, archivo o dependencia nueva): detenete, no lo improvises. Informá al usuario y volvé a la Fase 2 para ajustar el plan; luego retomá acá.

### 4.3 🔴 Verificar que el componente importa

Para cada archivo Python de la tarea:

```bash
python -m py_compile {ruta/archivo.py}
python -c "import {modulo.con.puntos}"
```

Si falla, corregí y repetí. Los archivos que no son Python (templates, CSS, JavaScript) se revisan solo por lectura. La verificación de comportamiento llega en las Fases 4 a 6.

### 4.4 🔴 STOP — Presentar la tarea y obtener aprobación

Mostrá al usuario:

```
📋 T{n}/{TOTAL} — {nombre} ({tipo})
Cubre: {ACn, ...}

📄 Archivos:
- {ruta1}  (crear | modificar)
- {ruta2}  (crear | modificar)

✏️ Contenido de cada archivo (o diff si es modificar)

✔ Verificación de imports: ok
```

Pedí una de estas tres respuestas (vocabulario común, ver `conventions.md`):

- **[aprobar]** — se cierra la tarea.
- **[ajustar {indicación}]** — modificá los archivos, repetí el 4.3 y volvé a presentar.
- **[rechazar]** — preguntá el motivo y rehacé la tarea desde el 4.2, o volvé a la Fase 2 si el problema está en el plan. Una tarea no se omite en silencio: solo se salta si el plan la marca explícitamente como **[saltar]**.

Cualquier otra respuesta no se interpreta: preguntá cuál de las tres opciones corresponde. Solo **[aprobar]** avanza.

### 4.5 🔴 Cerrar la tarea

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
```

Comprueba que todas las tareas están `[x]` y que cada archivo listado en el plan existe. Si falla, volvé al Paso 4 con la tarea indicada. No avances hasta que pase.

---

## ✅ Checklist de Salida

- [ ] `validate-setup.py --plan {US_ID} --criteria {M} --complete` pasó sin errores.
- [ ] Cada tarea fue aprobada por el usuario con **[aprobar]**.
- [ ] Los imports de todos los archivos Python verificados (`py_compile` e `import`).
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
