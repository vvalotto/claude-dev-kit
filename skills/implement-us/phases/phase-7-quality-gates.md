# Fase 7: Quality Gates

**Objetivo:** Medir la calidad del código **de los componentes afectados por esta US** (los archivos del plan) con números objetivos y dejar el resultado en `quality/reports/{US_ID}-quality.json`, que leen las Fases 8 y 9.

> **📌 Instrucción de ejecución:** Seguir este archivo de arriba a abajo, en el orden en que aparecen los pasos. No saltar ni reordenar.

**Principios**

- Se mide **solo lo que esta US creó o modificó**: los archivos `.py` de producción que lista el plan. No se mide el árbol completo ni se calcula el alcance con `git diff`.
- **Primera opción: CodeGuard.** Si `docs/plans/{US_ID}-context.md` dice `codeguard: true` y el ejecutable está disponible, el análisis estático lo hace CodeGuard. Si no, se usan `pylint` y `radon` con los umbrales del proyecto. La cobertura se mide siempre con `pytest-cov`, porque CodeGuard no la mide.
- Los umbrales son **del proyecto**, en `pyproject.toml` (los dejó la Fase 0). Esta fase no los cambia ni los relaja.
- Un script ejecuta las herramientas, compara y escribe el informe. El agente **no calcula ni escribe el JSON a mano**.

---

## Paso 1 🔴 — Verificar precondiciones

```bash
python .claude/scripts/validate-setup.py --context {US_ID}
python .claude/scripts/validate-setup.py --plan {US_ID} --criteria {M} --complete
pytest -q
```

`{M}` es la cantidad de criterios de aceptación de la HU. Si alguno falla, **no avances**: volvé a la fase que corresponda (plan incompleto → Fase 3; tests rojos → la fase del test que falla).

---

## Paso 2 🔴 — Iniciar tracking

```bash
python .claude/tracking/tracker_cli.py start-phase 7 "Quality Gates"
```

---

## Paso 3 — Ejecutar la puerta de calidad

```bash
python .claude/scripts/validate-setup.py --quality {US_ID}
```

El script:

1. toma los archivos `.py` de producción del plan (excluye `tests/`);
2. elige la herramienta: **CodeGuard** si `codeguard: true` y está instalado; si el contexto lo pide y no está instalado, avisa y usa `pylint` y `radon`, dejando el motivo en `fallback` del informe;
3. lee los umbrales de `pyproject.toml` (ver tabla) y falla si falta alguno;
4. mide la cobertura (líneas y ramas) **solo de esos archivos**;
5. escribe `quality/reports/{US_ID}-quality.json` con `estado` calculado y termina con código 1 si es `RECHAZADO`.

| Umbral | Con CodeGuard | Con `pylint` y `radon` |
|--------|---------------|------------------------|
| Nota mínima de pylint | `[tool.codeguard]` → `min_pylint_score` | `[tool.pylint.main]` → `fail-under` |
| CC máxima por función | `[tool.codeguard]` → `max_cyclomatic_complexity` | `[tool.claude-dev-kit.quality-gates]` → `cc_max` |
| MI mínimo (opcional) | no se usa | `[tool.claude-dev-kit.quality-gates]` → `mi_min` |
| Cobertura mínima | `[tool.coverage.report]` → `fail_under` | `[tool.coverage.report]` → `fail_under` |

**Qué bloquea con CodeGuard:** CodeGuard siempre termina con código 0 y su severidad `error` suele indicar una herramienta que no está instalada, así que el script decide por el JSON:

- bloquean los hallazgos `warning` o `error` de los checks **Pylint** (nota bajo el mínimo), **Complexity** (función sobre el máximo) y **Security**, y todo hallazgo de seguridad que mencione un secreto fijo (`hardcoded`), aunque CodeGuard lo marque `info`;
- si uno de esos tres checks no pudo ejecutarse (herramienta faltante u omitido), también bloquea: no se aprueba lo que no se midió;
- el resto (PEP8, docstrings, imports sin usar, código muerto, ortografía, tipos) no bloquea: queda en `advertencias` y se muestra en el Paso 5. Un check no bloqueante que no se ejecutó (por ejemplo `vulture` o `codespell` sin instalar) también queda como advertencia.

Si el script termina con código 0, andá al Paso 5.

---

## Paso 4 — Diagnosticar un rechazo

Leé `hallazgos` en `quality/reports/{US_ID}-quality.json` y decidí según la métrica:

| Métrica en falla | Origen | Vuelve a |
|------------------|--------|----------|
| `pylint`, `cc`, `mi`, `codeguard` | La forma del código | **Fase 3**: reabrí la tarea del componente (`- [ ] T{n}`) y corregilo ahí |
| `cobertura` | Faltan casos de caja blanca | **Fase 4**: los casos que cubren cada rama (una CC alta implica más casos mínimos) |

Una CC alta se corrige **partiendo la función**, no subiendo el umbral. Después de corregir, volvé a ejecutar el Paso 1 y el Paso 3.

**Nunca** edites `pyproject.toml` para que pase la puerta. Si el usuario decide que una métrica no aplica a un componente (por ejemplo, código heredado que no se toca), es una **excepción**: solo vale con sus palabras `[aceptar excepción {métrica}: {motivo}]`, y se registra volviendo a ejecutar con:

```bash
python .claude/scripts/validate-setup.py --quality {US_ID} --accept {métrica}="{motivo}"
```

`{métrica}` es una de `pylint`, `cc`, `mi`, `cobertura`, `codeguard`. La excepción cubre únicamente esa métrica y queda en `excepciones` y `observaciones` del informe. No propongas excepciones por tu cuenta: primero intentá corregir.

Si tras 2 intentos de corrección sigue rechazado, informá al usuario antes de continuar.

---

## Paso 5 🔴 — STOP — Presentar y obtener aprobación

Presentá al usuario, tomándolo del informe (no de memoria):

- la herramienta usada (`herramienta`) y, si hay, el `fallback`;
- una tabla `métrica → valor → umbral → estado`;
- las `advertencias` que no bloquean;
- las `excepciones` aceptadas, si las hay.

Pedí una de estas tres respuestas (vocabulario común, ver `conventions.md`):

- **[aprobar]** — se avanza.
- **[ajustar {indicación}]** — aplicá lo indicado, repetí el Paso 3 y volvé a presentar.
- **[rechazar]** — preguntá el motivo y volvé al Paso 4.

Cualquier otra respuesta no se interpreta: preguntá cuál de las tres opciones corresponde. Solo **[aprobar]** avanza.

---

## ✅ Checklist de Salida

- [ ] `validate-setup.py --quality {US_ID}` terminó con `estado: APROBADO`.
- [ ] El informe `quality/reports/{US_ID}-quality.json` existe y no fue editado a mano.
- [ ] `pyproject.toml` no fue modificado para que pase la puerta.
- [ ] Toda excepción fue pedida por el usuario con `[aceptar excepción …]` y figura en el informe.
- [ ] El usuario respondió **[aprobar]**.

Si algún ítem queda sin marcar, no cierres la fase.

---

## Paso 6 🔴 — Cerrar tracking

```bash
python .claude/tracking/tracker_cli.py end-phase 7
```

Informá en una línea: `✅ Fase 7 completa: {herramienta}, {N} archivos, cobertura {X}%`. Devolvé el control al orquestador (`skill.md`), que decide la próxima fase.

---

**Fase anterior:** [Fase 6: Validación BDD](./phase-6-bdd-validation.md)
**Siguiente fase:** [Fase 8: Documentación](./phase-8-documentation.md)
