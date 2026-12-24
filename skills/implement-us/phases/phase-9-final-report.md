# Fase 9: Reporte Final

**Objetivo:** Dejar un reporte de la US en `docs/reports/{US_ID}-report.md`: qué se implementó, cómo se verificó, con qué calidad y qué queda pendiente.

> **📌 Instrucción de ejecución:** Seguir este archivo de arriba a abajo, en el orden en que aparecen los pasos. No saltar ni reordenar.

**Principios**

- Los **hechos** (componentes, criterios y su resultado, cantidad de tests, calidad, tiempos) los escribe el script a partir de los artefactos de la US. No se copian a mano ni se reconstruyen de memoria.
- El agente escribe **solo cuatro secciones**: resumen ejecutivo, deuda técnica, próximos pasos y lecciones aprendidas. Se basan en lo que ocurrió en esta US, sin inventar.
- No hay estimaciones de tiempo: el reporte muestra el tiempo efectivo medido por el tracking.
- Hay un único formato de reporte para todos los perfiles: `.claude/templates/reporting/implementation-report.md`.

---

## Paso 1 🔴 — Verificar precondiciones

```bash
python .claude/scripts/validate-setup.py --context {US_ID}
python .claude/scripts/validate-setup.py --plan {US_ID} --criteria {M} --complete
python .claude/scripts/validate-setup.py --docs {US_ID}
jq -r '.estado' quality/reports/{US_ID}-quality.json
```

`{M}` es la cantidad de criterios de aceptación de la HU. Si algún comando falla o el estado no es `APROBADO`, **no avances**: volvé a la fase que corresponda.

---

## Paso 2 🔴 — Iniciar tracking

```bash
python .claude/tracking/tracker_cli.py start-phase 9 "Reporte Final"
```

---

## Paso 3 — Generar los hechos del reporte

```bash
python .claude/scripts/validate-setup.py --report {US_ID}
```

Crea `docs/reports/{US_ID}-report.md` con:

| Sección | Fuente |
|---------|--------|
| Datos de la US | `docs/plans/{US_ID}-context.md` |
| Componentes implementados | `docs/plans/{US_ID}-plan.md` (tareas, archivos y criterios que cubren) |
| Criterios de aceptación | `.feature` + `reports/bdd-results.xml`, una fila por escenario (los de verificación manual se marcan como tales) |
| Tests | cantidad recolectada por pytest en `tests/unit` y `tests/integration`, y escenarios BDD pasando |
| Calidad de código | `quality/reports/{US_ID}-quality.json`: herramienta, métricas contra umbrales y excepciones aceptadas |
| Tiempo | `.claude/tracking/{US_ID}-tracking.json`: tiempo efectivo total y por fase hasta este momento |

Si el reporte ya existe, el script no lo pisa: borralo solo si querés regenerarlo desde cero. Si no hay tracking, la sección de tiempo lo dice y el reporte se genera igual.

---

## Paso 4 — Completar las secciones del agente

Reemplazá cada comentario `<!-- AGENTE: ... -->` del reporte por texto:

| Sección | Qué va |
|---------|--------|
| Resumen ejecutivo | 3 a 5 líneas: qué aporta la US al usuario y cómo terminó |
| Deuda técnica | Excepciones de calidad aceptadas, simplificaciones y hallazgos no bloqueantes que quedaron (por ejemplo, las `advertencias` de `quality.json`). Si no hay, `Ninguna` |
| Próximos pasos | Tareas concretas que siguen: integración con el resto del sistema, historias relacionadas. Si no hay, `Ninguno` |
| Lecciones aprendidas | Qué funcionó y qué mejorar, sacado de lo ocurrido en la US (fases reabiertas, criterios ajustados, rechazos) |

Escribí solo hechos de esta US. No agregues métricas ni tiempos a mano: ya están en las secciones generadas.

---

## Paso 5 🔴 — Verificar y obtener aprobación

```bash
python .claude/scripts/validate-setup.py --report {US_ID} --check
```

Falla si quedan secciones del agente sin completar o variables sin reemplazar. Corregí y repetí.

> **🚫 STOP — Presentar y obtener aprobación.** Mostrale al usuario el reporte completo y su ruta: `docs/reports/{US_ID}-report.md`.

Pedí una de estas tres respuestas (vocabulario común, ver `conventions.md`):

- **[aprobar]** — se cierra la US.
- **[ajustar {indicación}]** — aplicá lo indicado en las secciones del agente, repetí el Paso 5 y volvé a presentar.
- **[rechazar]** — preguntá el motivo y volvé al paso que corresponda.

Cualquier otra respuesta no se interpreta: preguntá cuál de las tres opciones corresponde. Solo **[aprobar]** avanza.

---

## ✅ Checklist de Salida

- [ ] `validate-setup.py --report {US_ID} --check` pasó sin errores.
- [ ] Las secciones generadas no fueron editadas a mano.
- [ ] El usuario respondió **[aprobar]**.

Si algún ítem queda sin marcar, no cierres la fase.

---

## Paso 6 🔴 — Cerrar tracking

```bash
python .claude/tracking/tracker_cli.py end-phase 9
python .claude/tracking/tracker_cli.py end
```

`end-phase` cierra solo la Fase 9. `end` cierra el tracking completo de la US (la marca como completada y muestra el tiempo total acumulado) y se invoca una sola vez, **después** de `end-phase 9`. El detalle por fase está en `/track-report`.

Informá en una línea: `✅ Fase 9 completa: reporte en docs/reports/{US_ID}-report.md`. Devolvé el control al orquestador (`skill.md`): el skill terminó.

---

**Fase anterior:** [Fase 8: Documentación](./phase-8-documentation.md)
