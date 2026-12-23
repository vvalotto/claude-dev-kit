# Fase 1: Generación de Escenarios BDD

**Objetivo:** Traducir los criterios de aceptación de la Historia de Usuario en escenarios Gherkin ejecutables con pytest-bdd, y obtener la aprobación del usuario.

> **📌 Instrucción de ejecución:** Seguir este archivo de arriba a abajo, en el orden en que aparecen los pasos. No saltar ni reordenar.

---

## Paso 1 🔴 — Verificar precondiciones

Validá el contexto generado en Fase 0:

```bash
python .claude/scripts/validate-setup.py --context {US_ID}
```

Si falla, **no avances**: informá qué falta y completá Fase 0 primero.

Leé `bdd` de `docs/plans/{US_ID}-context.md`:

- `bdd: false` → esta fase **no aplica**. No ejecutes ningún otro paso y devolvé el control al orquestador (`skill.md`).
- `bdd: true` → seguí con el Paso 2.

---

## Paso 2 🔴 — Iniciar tracking

Ejecutá antes de cualquier otra acción en esta fase:

```bash
python .claude/tracking/tracker_cli.py start-phase 1 "Generación de Escenarios BDD"
```

---

## Paso 3 — Leer criterios y configuración BDD

1. Leé el archivo indicado en `us_file` de `docs/plans/{US_ID}-context.md`. Numerá los criterios de aceptación en el orden en que aparecen: `AC1`, `AC2`, … `ACn`.
2. Leé `bdd_config` del perfil activo (`.claude/skills/implement-us/customizations/{profile}.json`). Toda clave que el perfil no defina (por ejemplo `feature_template`) se toma del `bdd_config` de `.claude/skills/implement-us/config.json`.
3. Leé el template indicado en `bdd_config.feature_template` (ruta relativa a `.claude/`). Usalo como **referencia estructural**: no lo copies literal, completalo con los escenarios de la HU.

---

## Paso 4 — Generar escenarios Gherkin

**Idioma.** Keywords en inglés (`Feature`, `Scenario`, `Given`, `When`, `Then`, `And`) y texto en español. No uses `# language:` ni keywords en español (`Dado`, `Cuando`, `Entonces`): con pytest-bdd, un archivo con cabecera en inglés y keywords en español pasa en verde **sin ejecutar ningún paso**.

**Cobertura.** Por cada criterio `ACn`:

1. Al menos **1 escenario** que verifique exactamente lo que el criterio afirma.
2. Si el criterio menciona un error, un límite o un estado alternativo, **1 escenario más** por cada uno.

**Criterios solo-JavaScript.** Si un criterio solo se puede verificar en el navegador (comportamiento de JavaScript sin servidor), pytest no puede ejecutarlo: **no escribas un escenario**. Registralo en la sección `## Verificación manual` de `docs/plans/{US_ID}-test-design.md` (creá el archivo si no existe) con una fila `ACn | motivo | cómo verificarlo a mano`, y avisale al usuario. La Fase 6 le pide que lo confirme. En el Paso 6, pasalo con `--manual` (por ejemplo `--manual 3,5`).

**Nombre.** `Scenario: AC1 — {comportamiento}`. Sin tags (`@US-…`): pytest-bdd los convierte en marks y falla con `--strict-markers`.

**Vocabulario.** Si `bdd_config.step_patterns` existe, usá esas frases. Ante pasos repetidos entre escenarios, reutilizá exactamente la misma redacción.

**Estructura:**

- **Given**: estado inicial del sistema.
- **When**: acción del usuario o evento.
- **Then**: resultado observable y verificable.

**Buenas prácticas:**

✅ Escenarios independientes: cada uno se ejecuta solo.
✅ Un escenario = un comportamiento.
✅ Términos del dominio.
✅ Si el criterio está a nivel de contrato público (código HTTP, widget visible), ese nivel es válido.

❌ Detalles internos (clases, tablas, métodos), varios comportamientos por escenario, dependencias entre escenarios.

---

## Paso 5 — Guardar el archivo feature

Ruta: `tests/features/{US_ID}-{slug}.feature`.

**Slug:** título de la HU en minúsculas, sin tildes (`ó`→`o`, `ñ`→`n`), con todo carácter que no sea letra o número reemplazado por un guion, sin guiones repetidos ni en los extremos.
Ejemplos: "Alta de producto (v2)" → `alta-de-producto-v2`; "Gestión de envíos" → `gestion-de-envios`.

Antes de escribir, buscá un archivo previo:

```bash
ls tests/features/{US_ID}-*.feature 2>/dev/null
```

- **No existe:** escribilo.
- **Existe:** preguntá al usuario **[reutilizar]** (conservalo, saltá al Paso 6) o **[rehacer]** (se sobrescribe). No asumas ninguna.
- **Hay más de uno:** frená e informá al usuario.

---

## Paso 6 🔴 — Validar el archivo

```bash
python .claude/scripts/validate-setup.py --feature {US_ID} --criteria {M}            # agregá --manual {N,…} solo si hay criterios de verificación manual
```

`{M}` es la cantidad de criterios `AC` numerados en el Paso 3. El script comprueba que:

- existe exactamente un `tests/features/{US_ID}-*.feature`;
- no hay `# language:` ni keywords en español;
- cada escenario tiene `When` y `Then`, y `Given` (propio o del `Background`);
- cada criterio `AC1…AC{M}` (salvo los de `--manual`) tiene al menos un escenario `AC{n} — …` y no hay escenarios para criterios inexistentes;
- no hay tags `@US-…`.

Si falla, corregí el archivo y volvé a ejecutarlo. No avances al Paso 7 hasta que pase.

---

## Paso 7 🔴 — Obtener aprobación del usuario

Presentá:

- la ruta del archivo;
- una tabla `ACn → escenario(s)` (deja a la vista si algún criterio quedó sin cubrir);
- el resultado del Paso 6.

Pedí una de estas tres respuestas (vocabulario común, ver `conventions.md`):

- **[aprobar]** — se avanza.
- **[ajustar {indicación}]** — modificá el archivo, repetí el Paso 6 y volvé a presentar.
- **[rechazar]** — descartá el archivo y volvé al Paso 3.

Cualquier otra respuesta no se interpreta: preguntá cuál de las tres opciones corresponde. Solo **[aprobar]** avanza.

---

## ✅ Checklist de Salida

- [ ] `tests/features/{US_ID}-{slug}.feature` existe en disco.
- [ ] `validate-setup.py --feature {US_ID}` pasó sin errores.
- [ ] Todos los criterios `AC1…ACn` tienen al menos un escenario.
- [ ] El usuario respondió **[aprobar]**.

Si algún ítem queda sin marcar, no cierres la fase.

---

## Paso 8 🔴 — Cerrar tracking

```bash
python .claude/tracking/tracker_cli.py end-phase 1
```

Informá en una línea: `✅ Fase 1 completa: {N} escenarios para {M} criterios`. Devolvé el control al orquestador (`skill.md`), que decide la próxima fase.

---

**Fase anterior:** [Fase 0: Validación de Contexto](./phase-0-validation.md)
