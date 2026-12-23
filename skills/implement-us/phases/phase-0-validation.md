# Fase 0: Validación de Contexto

**Objetivo:** Verificar que el entorno y el proyecto están listos para los quality gates, obtener y congelar la Historia de Usuario, decidir si lleva BDD y generar el archivo de contexto que guía todas las fases siguientes.

> **📌 Instrucción de ejecución:** Seguir este archivo de arriba a abajo, en el orden en que aparecen los pasos. No saltar ni reordenar.

---

## Antes de empezar — ¿ya hay un contexto para esta US?

Ejecutá:

```bash
ls docs/plans/{US_ID}-context.md 2>/dev/null
```

Si **no existe**, seguí con el Paso 1.

Si **existe** (la sesión anterior se interrumpió), validalo:

```bash
python .claude/scripts/validate-setup.py --context {US_ID}
```

- Si es válido, preguntá al usuario:
  - **[retomar]** — conservá el contexto existente, no repitas esta fase y devolvé el control al orquestador (`skill.md`), que determina la próxima fase pendiente según los artefactos que ya existen.
  - **[rehacer]** — empezá desde el Paso 1; el contexto se sobrescribe en el Paso 7.
- Si es inválido, informá qué claves faltan y empezá desde el Paso 1.

Esperá una de esas dos respuestas. No asumas ninguna.

---

## Paso 1 🔴 — Determinar el perfil activo

1. Leé la clave `profile` de `.claude/config.json` (la genera el instalador y `/adapt-project`). Ese valor es `{PROFILE}`.
   - Si el archivo o la clave no existen (instalación manual), preguntá al usuario qué perfil de `.claude/skills/implement-us/customizations/` aplica y registralo en `.claude/config.json` para no volver a preguntar.
2. Confirmá que existe `.claude/skills/implement-us/customizations/{PROFILE}.json`.

   > **🚫 STOP — No avances si ese archivo no existe.** Informá al usuario y esperá su indicación.

3. Si existe `docs/plans/PROJECT-CONTEXT.md` (lo genera `/adapt-project`), leelo.
   - **Precedencia:** lo que `PROJECT-CONTEXT.md` documenta sobre arquitectura, rutas y estructura **prevalece sobre el perfil**. Anotá qué difiere del perfil para registrarlo en el Paso 7.
4. Determiná `{ARCHITECTURE_PATTERN}`: el definido en `PROJECT-CONTEXT.md` si lo redefine; si no, `variables.architecture_pattern.default` del perfil; y si el perfil no lo define (ej. `generic-python`), el de `.claude/skills/implement-us/config.json`.

---

## Paso 2 🔴 — Verificar entorno y herramientas

Ejecutá:

```bash
python .claude/scripts/validate-setup.py --tools
```

El comando revisa, según el perfil activo:

| Qué | Por qué |
|-----|---------|
| Intérprete de Python en uso (avisa si no es un entorno virtual) | Evita validar contra un Python distinto del que correrá los tests |
| `pytest`, `pytest-cov`, `pylint`, `radon` | Fases 4 a 7 |
| Plugins de test que declara el perfil (`pytest-qt`, `pytest-asyncio`, `pytest-flask`, …) | Fases 4 a 6 |
| `git` | Fase 7 (alcance por archivos de la US); es un aviso, no bloquea |
| `jq` | Lectura de JSON en las Fases 3 a 9; es un aviso, no bloquea |
| `codeguard` | Primera opción para la puerta de calidad de la Fase 7. Se detecta si el ejecutable está instalado o el proyecto configura `[tool.codeguard]`; requiere Python 3.11 o superior |

Interpretá el resultado:

- **Exit code distinto de 0:** el comando lista cada herramienta que falta con su `pip install`.

  > **🚫 STOP — Faltan herramientas.** Mostrale la lista al usuario y esperá a que las instale. Volvé a ejecutar el comando hasta que termine sin errores.

- **Línea `CODEGUARD: detectado`:** proponeselo al usuario como **primera opción** de la puerta de calidad de la Fase 7 (mide solo los archivos de la US). Si acepta, registrá `codeguard: true`; si prefiere `pylint` y `radon`, registrá `codeguard: false`. Si el comando avisó que requiere Python 3.11 o superior, decíselo antes de preguntar.
- **Línea `CODEGUARD: no detectado`:** registrá `codeguard: false`; la Fase 7 usará `pylint` y `radon`.

`pytest-bdd` no se verifica acá: se verifica en el Paso 4, una vez decidido si la HU lleva BDD.

---

## Paso 3 🔴 — Preparar el proyecto para los quality gates

Los umbrales de calidad son **del proyecto** y viven en `pyproject.toml`. Las herramientas leen sus propios umbrales de ahí, de modo que el valor es el mismo en tu máquina, en CI y en este skill. El perfil solo aporta valores **sugeridos** para cuando el proyecto todavía no definió los suyos.

### 3.1 Leer lo que el proyecto ya define

Si no existe `pyproject.toml`, creá uno mínimo (`[tool.claude-dev-kit]` vacío) y seguí. Si existe, buscá estas claves:

| Umbral | Clave en `pyproject.toml` |
|--------|---------------------------|
| Pylint mínimo | `[tool.pylint.main]` → `fail-under` |
| Largo de línea | `[tool.pylint.format]` → `max-line-length` |
| Coverage mínimo | `[tool.coverage.report]` → `fail_under` |
| CC máximo por función | `[tool.claude-dev-kit.quality-gates]` → `cc_max` |
| MI mínimo | `[tool.claude-dev-kit.quality-gates]` → `mi_min` |

Con `codeguard: true`, el pylint mínimo y la complejidad se leen de `[tool.codeguard]` (`min_pylint_score`, `max_cyclomatic_complexity`, `max_line_length`); no los dupliques en las secciones de pylint ni del kit. El coverage sí va en `[tool.coverage.report]`, porque CodeGuard no lo mide.

### 3.2 Completar lo que falta con los valores sugeridos

Si falta alguna clave, obtené los valores sugeridos (config base + perfil, el perfil tiene prioridad):

```bash
python - <<'PY'
import json
base = json.load(open(".claude/skills/implement-us/config.json"))
perfil = json.load(open(".claude/skills/implement-us/customizations/{PROFILE}.json"))
qg = dict(base.get("quality_gates", {})); qg.update(perfil.get("quality_gates", {}))
print("pylint_min   =", qg["pylint"]["min_score"])
print("cc_max       =", qg["cyclomatic_complexity"]["max_per_function"])
print("mi_min       =", qg.get("maintainability_index", {}).get("min_score", "N/A"))
print("coverage_min =", qg["coverage"]["min_percent"])
print("pylint_disable =", qg["pylint"].get("disable_checks", []))
PY
```

Presentale al usuario **solo los valores que faltan**, junto con `max-line-length = 120` como valor sugerido, y pedile que los confirme o los ajuste. Esperá su respuesta. Después escribí en `pyproject.toml` únicamente las claves que faltaban, sin pisar las que ya estaban.

Con `codeguard: true`:

```toml
[tool.codeguard]
min_pylint_score = {pylint_min}
max_cyclomatic_complexity = {cc_max}
max_line_length = 120

[tool.coverage.report]
fail_under = {coverage_min}
```

Con `codeguard: false`:

```toml
[tool.pylint.main]
fail-under = {pylint_min}

[tool.pylint.format]
max-line-length = 120

[tool.coverage.report]
fail_under = {coverage_min}

[tool.claude-dev-kit.quality-gates]
cc_max = {cc_max}
mi_min = {mi_min}   # omitir si ningún nivel define maintainability_index
```

Si el perfil sugiere `pylint_disable` (por ejemplo `too-few-public-methods`), mostralo junto con los demás valores. Con la confirmación del usuario, escribí también (con o sin CodeGuard, porque CodeGuard ejecuta pylint con la configuración del proyecto) solo los mensajes que el proyecto todavía no desactiva:

```toml
[tool.pylint.messages_control]
disable = ["{mensaje_1}", "{mensaje_2}"]
```

> No desactives los mensajes de docstring faltante (`C0114`, `C0115`, `C0116`): el gate de Pylint debe medir también eso, y la Fase 8 pide docstrings.

Esta decisión se toma **una sola vez por proyecto**: en las US siguientes los umbrales ya están en `pyproject.toml` y no se vuelven a preguntar.

### 3.3 Configurar pytest

Asegurate de que `pyproject.toml` tenga (`branch = true` porque la Fase 4 mide cobertura de ramas):

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
markers = [
  "unit: tests unitarios",
  "integration: tests de integración",
  "bdd: escenarios BDD",
]

[tool.coverage.run]
branch = true
```

Registrá además los marcadores que declara el perfil (`test_framework_config.markers` de `.claude/skills/implement-us/customizations/{PROFILE}.json`, en formato `"nombre: descripción"`), agregando solo los que falten en `markers`. **No agregues `--strict-markers`**: un proyecto con marcadores propios dejaría de correr.

> `testpaths = ["tests"]` es intencional: abarca los tests unitarios, de integración y los `step_defs/` BDD (Fases 4 a 7). No lo restrinjas a un subdirectorio o quedarían afuera los tests BDD.

### 3.4 Detectar configuración que pisa a `pyproject.toml`

```bash
ls .pylintrc pytest.ini tox.ini 2>/dev/null
```

Si existe `.pylintrc`, pylint lo usa **y descarta** la sección de `pyproject.toml`. Si existe `pytest.ini`, pytest hace lo mismo. Si aparece alguno, avisale al usuario qué configuración quedaría ignorada y ofrecele migrar sus valores a `pyproject.toml`. **No borres ningún archivo** sin su confirmación.

### 3.5 Directorios de tests

```bash
mkdir -p tests/unit tests/integration
```

Si falta `tests/conftest.py` y el perfil define `test_framework_config.required_fixtures`, avisale al usuario: esos fixtures los crea la Fase 4. No lo crees acá.

---

## Paso 4 🔴 — Obtener la Historia de Usuario y decidir BDD

### 4.1 Fuente de la HU

Buscá la fuente guardada del proyecto en `pyproject.toml`:

```toml
[tool.claude-dev-kit.sources]
hu = "docs/user-stories/{US_ID}.md"   # ruta o patrón local, o: "github-issues", "jira"
```

- Si existe, mostrásela al usuario para confirmar.
- Si no existe, preguntale dónde está la HU (documento local, GitHub Issue, Jira u otro sistema), y guardá la respuesta en esa clave. Es la única vez que se pregunta por proyecto.

### 4.2 Leer la HU

Leela de esa fuente con la herramienta que corresponda (archivo local, `gh issue view`, el conector de Jira disponible). Extraé:

- Título
- Criterios de aceptación
- Puntos de estimación (un número entero; si la HU no los tiene, usá `0`)
- Prioridad

> **🚫 STOP — Si no podés acceder a la fuente**, pedile al usuario que pegue el texto de la HU. No continúes sin el texto completo.

> **🚫 STOP — Si la HU no tiene criterios de aceptación**, informalo. Sin criterios no se pueden generar escenarios ni un plan verificable. Esperá a que el usuario los agregue.

### 4.3 Congelar la HU

- Si la fuente es un **archivo local**, no copies nada: `us_file` apunta a ese archivo.
- Si la fuente es **externa** (Issue, ticket u otro), guardá una copia en `docs/plans/{US_ID}-us.md` con este formato, y `us_file` apunta a ella:

```markdown
# {US_ID} — {US_TITLE}

Fuente: {fuente} (leída el {fecha})

{descripción de la HU}

## Criterios de aceptación

1. ...
```

Desde acá, **las demás fases leen siempre `us_file`** y no vuelven a la fuente original. Si la HU cambia en la fuente mientras se implementa, el skill sigue trabajando contra esta copia.

### 4.4 Decidir BDD — una sola confirmación

La decisión depende de una pregunta: **¿esta HU cambia el comportamiento observable del sistema?**

| Respuesta | BDD |
|-----------|-----|
| Sí: funcionalidad nueva, mejora de comportamiento o corrección de un bug | ✅ Sí (en un bug, un escenario que reproduce el error) |
| No: refactorización, eliminación de code smells, configuración, documentación | ❌ No |

Presentale al usuario, en un solo mensaje, lo que entendiste de la HU y la propuesta:

> **HU:** {US_ID} — {US_TITLE} ({puntos} puntos, prioridad {prioridad})
> **Criterios de aceptación:** {cantidad} — {resumen}
> **Tipo:** {etiqueta libre: nueva funcionalidad / mejora / bug / refactorización / otro}
> **BDD propuesto:** {Sí / No} — {motivo en una frase}
>
> Respondé:
> - **[confirmar]** para continuar
> - **[sin-bdd]** para forzar sin BDD
> - **[con-bdd]** para forzar con BDD
> - **[ajustar]** si algo de lo leído o de la propuesta es incorrecto

Esperá una de esas respuestas. Si el usuario escribe otra cosa (una pregunta, un comentario), respondela y volvé a pedir la confirmación: **no la asumas**.

> **Precedencia:** si el skill se invocó con `--skip-bdd`, BDD queda en **No** sin importar la propuesta. Informalo en el mensaje.

### 4.5 Si BDD aplica

```bash
python .claude/scripts/validate-setup.py --tools --bdd
mkdir -p tests/features tests/step_defs
```

Si el primer comando falla, aplicá el mismo 🚫 STOP del Paso 2.

---

## Paso 5 🔴 — Iniciar tracking

Recién ahora están disponibles el título y los puntos de la HU. `{PRODUCT}` es el valor de `--producto` o, si no se indicó, el default `main`.

```bash
python .claude/tracking/tracker_cli.py init {US_ID} "{US_TITLE}" {STORY_POINTS} {PRODUCT}
python .claude/tracking/tracker_cli.py start-phase 0 "Validación de Contexto"
```

> Los pasos 1 a 4 quedan fuera del tracking: son verificaciones y una confirmación del usuario.

---

## Paso 6 🔴 — Validar la arquitectura de referencia

El objetivo es comprobar que el perfil activo describe la arquitectura real del proyecto.

1. **Ubicá la documentación de arquitectura.** Buscá primero la fuente guardada en `pyproject.toml` (`[tool.claude-dev-kit.sources]` → `architecture`). Si no hay, buscá en este orden: `docs/architecture*.md`, `ARCHITECTURE.md`, la sección de arquitectura del `README.md`. Si no encontrás ninguna, preguntale una vez al usuario si existe y dónde, y guardá la respuesta; si no está documentada, guardá `none`.
2. **Compará** el `{ARCHITECTURE_PATTERN}` del Paso 1 con esa documentación y con la estructura de carpetas real (por ejemplo, si existen las rutas base que define `component_structure` del perfil).
3. Registrá el resultado en `architecture_match`:
   - `true` — coinciden.
   - `false` — hay una discrepancia. **Avisale al usuario en una línea**, indicando qué difiere, y sugerile ejecutar `/adapt-project`. **No frenes la ejecución.**
   - `unknown` — no hay documentación ni código con qué comparar (proyecto nuevo).

---

## Paso 7 🔴 — Generar el archivo de contexto

Creá `docs/plans/{US_ID}-context.md`: un encabezado YAML que las fases leen y validan, y notas en prosa debajo. Escribí los textos entre comillas.

```markdown
---
us_id: "{US_ID}"
us_title: "{US_TITLE}"
us_points: {STORY_POINTS}
us_priority: "{prioridad}"
us_file: "{ruta del archivo de la HU}"
hu_source: "{fuente}"
hu_type: "{etiqueta libre}"
bdd: {true | false}
phases: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
profile: "{PROFILE}"
architecture_pattern: "{ARCHITECTURE_PATTERN}"
architecture_doc: "{ruta | none}"
architecture_match: {true | false | unknown}
project_context: {true | false}
codeguard: {true | false}
thresholds: "pyproject.toml"
---

# Contexto de Ejecución — {US_ID}

## Notas
- {Justificación de la decisión de BDD}
- {Diferencias con el perfil documentadas en PROJECT-CONTEXT.md, si las hay}
- {Discrepancia de arquitectura, si architecture_match es false}
```

Reglas:

- `phases` es la lista **final** de fases a ejecutar. Sin BDD se omiten la 1 y la 6: `[0, 2, 3, 4, 5, 7, 8, 9]`.
- `thresholds` es un **puntero**, no una copia: las fases leen los umbrales de `pyproject.toml`. Así hay una sola fuente.
- Las rutas de los artefactos no se copian acá: se leen de `.claude/skills/implement-us/artifacts.md`, que es la fuente de verdad.

---

## Paso 8 🔴 — Validar el archivo de contexto

```bash
python .claude/scripts/validate-setup.py --context {US_ID}
```

El comando verifica que estén todas las claves, que los valores tengan el tipo esperado y que `profile` apunte a un perfil existente. Si falla, indica qué clave falta o es inválida: corregila en `docs/plans/{US_ID}-context.md` y volvé a ejecutarlo **una vez**. Si sigue fallando, informá al usuario y no continúes.

---

## ✅ Checklist de Salida

Antes de avanzar, confirmá que:
- [ ] El perfil activo fue determinado y `customizations/{PROFILE}.json` existe
- [ ] `validate-setup.py --tools` terminó sin errores
- [ ] Los umbrales están definidos en `pyproject.toml`, confirmados por el usuario
- [ ] No quedó configuración (`.pylintrc`, `pytest.ini`) pisando a `pyproject.toml` sin que el usuario lo haya visto
- [ ] La HU fue leída, tiene criterios de aceptación y `us_file` existe en disco
- [ ] El usuario confirmó explícitamente la decisión de BDD
- [ ] `validate-setup.py --context {US_ID}` terminó sin errores (Paso 8)

---

## Paso 9 🔴 — Cerrar tracking

```bash
python .claude/tracking/tracker_cli.py end-phase 0
```

---

**Siguiente fase:** [Fase 1: Generación de Escenarios BDD](./phase-1-bdd.md) si `bdd: true`; si no, [Fase 2: Generación del Plan de Implementación](./phase-2-planning.md).
