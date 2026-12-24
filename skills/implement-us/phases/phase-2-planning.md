# Fase 2: Generación del Plan de Implementación

**Objetivo:** Crear un plan de implementación que traduzca cada criterio de aceptación de la HU en tareas concretas, según la arquitectura del proyecto, y obtener la aprobación del usuario.

> **📌 Instrucción de ejecución:** Seguir este archivo de arriba a abajo, en el orden en que aparecen los pasos. No saltar ni reordenar.

---

## Paso 1 🔴 — Verificar precondiciones

Validá el contexto generado en Fase 0:

```bash
python .claude/scripts/validate-setup.py --context {US_ID}
```

Si falla, **no avances**: informá qué falta y completá Fase 0 primero.

Leé `bdd` de `docs/plans/{US_ID}-context.md`. Si es `true`, verificá que existe el feature de la Fase 1:

```bash
ls tests/features/{US_ID}-*.feature
```

Si no existe, **no avances**: la Fase 1 quedó incompleta.

Buscá un plan previo:

```bash
ls docs/plans/{US_ID}-plan.md 2>/dev/null
```

Si existe, preguntá al usuario **[reutilizar]** (conservalo y saltá al Paso 7 para volver a presentarlo) o **[rehacer]** (se sobrescribe en el Paso 5). No asumas ninguna.

---

## Paso 2 🔴 — Iniciar tracking

Ejecutá antes de cualquier otra acción en esta fase:

```bash
python .claude/tracking/tracker_cli.py start-phase 2 "Generación del Plan de Implementación"
```

---

## Paso 3 — Identificar patrón, criterios y componentes

1. Leé `docs/plans/{US_ID}-context.md`: `architecture_pattern`, `architecture_doc`, `architecture_match`, `profile` y `us_file`.
2. Leé el archivo `us_file` y numerá sus criterios de aceptación `AC1…ACn` (`{M}` = cantidad). Si `bdd: true`, leé también el `.feature`: sus escenarios `ACn — …` indican qué comportamiento debe quedar implementado.
3. Leé `component_structure` del perfil activo (`.claude/skills/implement-us/customizations/{profile}.json`). De ahí salen los componentes posibles, sus archivos y sus rutas (`base_path`).
4. Si `architecture_doc` no es `none`, leelo: sus convenciones tienen prioridad sobre el perfil.
5. Si `architecture_match` es `false`, avisalo en el plan: el perfil no coincide con el código real, y los componentes se definen según el patrón del proyecto.
6. **Contrato.** Para cada componente, derivá sus firmas públicas a partir de los criterios (AC), de las reglas de la guía de diseño del perfil (`design_guide`) y del `architecture_doc`. No inventes clases base ni rutas de import: si el proyecto ya tiene una clase base, usala.
7. **Perfiles BC-first** (`bc_feature`): `implementation_order` es el orden obligatorio. Incluí solo los componentes de esa lista que la US necesita, respetando el orden.

---

## Paso 4 — Identificar dependencias e integración

1. Revisá el código existente en las rutas de `base_path` de los componentes y en los puntos de registro del perfil (por ejemplo Factory/Coordinator, `app/__init__.py`, contenedor de dependencias).
2. Armá una tabla con una fila por cada elemento que la US toca:

   | Elemento | ¿Existe? | Acción |
   |---|---|---|
   | `{nombre}` (`{ruta}`) | sí / no | reutilizar / modificar / crear |

3. Dependencias de otras US: solo las que declara la HU. Si no declara ninguna, escribí "ninguna".
4. Librerías externas nuevas: listalas, pero no las instales en esta fase.
5. Si algo imprescindible no existe y no es parte de la US, marcalo `⚠ bloqueante` y planteáselo al usuario en el Paso 7. No lo resuelvas por tu cuenta.

---

## Paso 5 — Generar el plan

Escribí `docs/plans/{US_ID}-plan.md` usando `.claude/templates/planning/implementation-plan.md` como estructura. Si el perfil define `snippets.integration_checklist`, usalo como guía de la tarea de integración.

**Reglas del plan:**

- **Una tarea = un componente.** Cada tarea lleva un único checkbox con el formato `- [ ] T{n} — {Componente} ({tipo})`; los archivos van debajo como subitems **sin** checkbox, con su responsabilidad, el `Contrato:` y la línea `Cubre: AC1, AC2`. La Fase 3 marca el checkbox al terminar la tarea y usa `T{n}` para identificarla.
- **Contrato.** Cada tarea lleva `Contrato:` con las firmas públicas como subitems (nombre, parámetros con tipo, retorno y, tras un guion largo, excepciones y precondiciones relevantes). Si el componente no tiene API propia (cableado, templates, CSS, JavaScript), escribí `Contrato: ninguno — {motivo}`; no puede quedar vacío. En la Fase 3 los tests de caja negra se diseñan a partir de este contrato, antes de implementar.
- **Trazabilidad.** La matriz `ACn → tareas` incluye todos los criterios. Un criterio sin tarea significa que el plan está incompleto.
- **Orden.** Primero las tareas que no dependen de otras (modelo/schema antes que controlador/router). En perfiles BC-first, el `implementation_order` del perfil: cada tarea solo requiere que su dependencia exista e importe, no que esté testeada.
- **Integración.** Es la última tarea (conexión con los elementos existentes que el Paso 4 marcó como `modificar`).
- **Fuera del plan:** tests (Fases 4, 5 y 6), quality gates (Fase 7), documentación y reporte. Tampoco estimaciones de tiempo.

---

## Paso 6 🔴 — Validar el plan

```bash
python .claude/scripts/validate-setup.py --plan {US_ID} --criteria {M}
```

Comprueba que:

- existe `docs/plans/{US_ID}-plan.md`;
- no quedaron placeholders sin completar (`{COMPONENT_1_NAME}`, `{US_ID}`, etc.); los parámetros en minúscula de una ruta web, como `/reservas/{id}`, no cuentan;
- hay al menos una tarea con el formato `- [ ] T{n} — …`, con numeración consecutiva;
- cada tarea declara `Contrato:` con firmas como subitems o `ninguno — motivo`;
- cada `AC1…AC{M}` aparece en el `Cubre:` de al menos una tarea;
- ninguna tarea cita un criterio inexistente.

Si falla, corregí el plan y volvé a ejecutarlo. No avances al Paso 7 hasta que pase.

---

## Paso 7 🔴 — Obtener aprobación del usuario

Presentá:

- la ruta del plan;
- la matriz `ACn → tareas`;
- el contrato de cada tarea (las firmas que la Fase 3 testeará y luego implementará);
- la lista de tareas en su orden de ejecución;
- los elementos `⚠ bloqueante`, si hay;
- el resultado del Paso 6.

Pedí una de estas tres respuestas (vocabulario común, ver `conventions.md`):

- **[aprobar]** — se avanza.
- **[ajustar {indicación}]** — modificá el plan, repetí el Paso 6 y volvé a presentar.
- **[rechazar]** — descartá el plan y volvé al Paso 3.

Cualquier otra respuesta no se interpreta: preguntá cuál de las tres opciones corresponde. Solo **[aprobar]** avanza.

---

## ✅ Checklist de Salida

- [ ] `docs/plans/{US_ID}-plan.md` existe en disco.
- [ ] `validate-setup.py --plan {US_ID} --criteria {M}` pasó sin errores.
- [ ] Todos los criterios `AC1…AC{M}` están cubiertos por al menos una tarea.
- [ ] Cada tarea tiene su `Contrato:` y el usuario lo aprobó junto con el plan.
- [ ] El usuario respondió **[aprobar]**.

Si algún ítem queda sin marcar, no cierres la fase.

---

## Paso 8 🔴 — Cerrar tracking

```bash
python .claude/tracking/tracker_cli.py end-phase 2
```

Informá en una línea: `✅ Fase 2 completa: {N} tareas para {M} criterios`. Devolvé el control al orquestador (`skill.md`), que decide la próxima fase.

---

**Fase anterior:** [Fase 1: Generación de Escenarios BDD](./phase-1-bdd.md)
