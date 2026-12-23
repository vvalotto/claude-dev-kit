# Skill: adapt-project

**Comando:** `/adapt-project`

Calibra `implement-us` a la arquitectura real de un proyecto cuando ningún perfil de `customizations/` encaja tal cual. Genera un **perfil custom** (qué estructura y qué tests usa el proyecto), su **guía de diseño** (el *cómo*: clases base, reglas de dependencias, anti-patrones) y un documento de contexto. Se ejecuta **una vez por proyecto**, después de instalar el Dev Kit y antes de la primera US.

> **📌 Instrucción de ejecución:** seguir este archivo de arriba a abajo. Convención común: `.claude/skills/implement-us/conventions.md` (aprobación con **aprobar / ajustar / rechazar**).

**Cuándo usarlo:** si ningún perfil describe la arquitectura real del proyecto, o si una US ya corrida generó rutas y patrones que no coinciden con el código.

---

## Paso 0 🔴 — ¿Ya hay una adaptación?

```bash
jq -r '.profile' .claude/config.json 2>/dev/null
ls .claude/skills/implement-us/customizations/*-custom.json docs/plans/PROJECT-CONTEXT.md 2>/dev/null
```

Si ya existe un perfil `*-custom.json` o `docs/plans/PROJECT-CONTEXT.md`, preguntá:

> ⚠️ **Este proyecto ya tiene una adaptación previa** (perfil `{profile}`).
> - **[actualizar]**: se repite el diagnóstico. El perfil, la guía y el contexto actuales se renombran a `*.prev`, no se pisan.
> - **[cancelar]**: no se hace ningún cambio.

Esperá una de las dos respuestas. Sin adaptación previa, seguí con el Paso 1.

---

## Paso 1 🔴 — Diagnóstico del proyecto

Explorá el proyecto **sin preguntar nada todavía** (`Glob`, `ls`, `Grep`, `Read`):

1. **Estructura real:** raíz del código (`src/`, `app/`, otra); si hay carpetas por Bounded Context; capas reconocibles (`domain/application/infrastructure/api`, `entities/use_cases/interface_adapters/frameworks`, `services/repositories/schemas`).
2. **Tests:** dónde están (`tests/unit`, `tests/integration`…), runner, `conftest.py`, marcadores y plugins en `pyproject.toml` / `pytest.ini`.
3. **Convenciones del código:** clases base existentes, cómo se nombran y organizan los componentes, cómo se inyectan las dependencias.
4. **Documentación:** `CLAUDE.md`, `ARCHITECTURE.md`, `docs/architecture*.md`. Si declaran el patrón, ahorran preguntas.
5. **Ubicación de las Historias de Usuario:** `docs/user-stories/`, `docs/plans/`, `requirements/` u otra.

Para elegir el perfil base más cercano, listá los disponibles:

```bash
jq -r '"\(.profile_metadata.name): \(.profile_metadata.description)"' .claude/skills/implement-us/customizations/*.json
```

Presentá el resumen al usuario:

```
📋 Diagnóstico del proyecto

Estructura: {resumen}
Patrón inferido: {patrón}
Tests: {ubicación, runner, marcadores}
Convenciones detectadas: {clases base, nombres}
Ubicación de US: {ruta o "no detectada"}

Perfil base más cercano: {perfil} — {por qué}
```

---

## Paso 2 🔴 — Preguntas guiadas

Preguntá **solo lo que el Paso 1 no pudo inferir con confianza**; lo detectado se confirma en una línea ("Detecté X, ¿es correcto?"). Candidatas:

1. Patrón arquitectónico principal, si el diagnóstico fue ambiguo.
2. Organización de módulos: por feature / Bounded Context o por capa técnica.
3. Estructura real de los tests (carpetas por tipo, marcadores, fixtures compartidos).
4. Clases base o convenciones que los componentes nuevos deben respetar y que el código no deja claras.
5. Ubicación de las US, si no se encontró.

La herramienta de calidad (CodeGuard o pylint y radon) y los umbrales **no se preguntan acá**: los decide la Fase 0 de `implement-us` y viven en `pyproject.toml`.

No avances al Paso 3 con puntos sin resolver.

---

## Paso 3 🔴 — Generar los artefactos

Nombre: `{slug}-custom`, con el slug del proyecto en kebab-case. **Nunca edites un perfil o guía bundleados**: una actualización del Dev Kit los pisaría y dejarían de servir de referencia para otros proyectos.

### 3.1 Perfil

Copiá el perfil base a `.claude/skills/implement-us/customizations/{slug}-custom.json` y adaptalo a lo relevado:

- `profile_metadata`: `name` = `{slug}-custom` (debe coincidir con el archivo), `display_name`, `description` del proyecto real, `based_on` = perfil base.
- `variables`: `architecture_pattern.default`, `component_type`, `component_path` y `project_root` con las rutas reales.
- `component_structure`: `base_path`, archivos por componente y `test_files` según la estructura real.
- `test_framework_config`: `runner`, `fixtures_path`, `test_structure`, `markers` (formato `"nombre": "descripción"`) y plugins, según lo relevado en tests.
- `quality_gates`: solo valores **sugeridos**, tomados de lo que el proyecto ya configure (`.pylintrc`, `pyproject.toml`). Si no hay nada, dejá los del perfil base.
- `design_guide`: `guides/{slug}-custom.md` (ver 3.2).

### 3.2 Guía de diseño

Copiá la guía del perfil base a `.claude/skills/implement-us/guides/{slug}-custom.md` y adaptala: clases base reales, dirección de las dependencias, convenciones de nombres, anti-patrones y los comandos que verifican las reglas. Escribí solo lo que verificaste en el código o te confirmó el usuario; una regla inventada se convierte en un error en todas las US siguientes.

### 3.3 `.claude/config.json`

Creá o actualizá el archivo con la forma que genera el instalador. La clave que se lee es `profile`:

```json
{
  "version": "<la de install/config.json del Dev Kit instalado>",
  "profile": "{slug}-custom",
  "profile_name": "<display_name del perfil custom>",
  "adapted_at": "<timestamp ISO>",
  "architecture_pattern": "<variables.architecture_pattern.default>",
  "test_framework": "<test_framework_config.runner>",
  "component_types": ["<variables.component_type.available>"],
  "patterns": [],
  "variables": {}
}
```

### 3.4 Contexto del proyecto

Creá `docs/plans/PROJECT-CONTEXT.md`. Lo que documenta sobre arquitectura, rutas y estructura **prevalece sobre el perfil** en la Fase 0 de `implement-us`.

```markdown
# Contexto de Proyecto — {NOMBRE_PROYECTO}

Generado por `/adapt-project` el {FECHA}.

## Perfil activo
- **Perfil:** {slug}-custom (basado en {perfil base})

## Arquitectura real
{resumen del diagnóstico: estructura, capas, BCs}

## Decisiones del Paso 2
{cada pregunta con su respuesta}

## Diferencias con el perfil base
{lo que el perfil base no cubría y requirió ajuste}
```

---

## Paso 4 🔴 — Validar

```bash
python .claude/scripts/validate-setup.py --profile {slug}-custom
```

Comprueba que el JSON es válido, que están las claves que leen las fases, que los umbrales son números, que `design_guide` existe, que `.claude/config.json` apunta al perfil y que no es una copia sin adaptar.

- **Errores:** corregilos y repetí el comando. No sigas con errores.
- **Avisos de rutas inexistentes:** normales si el componente se crea en la primera US (un BC nuevo); revisalos igual.
- Si el diagnóstico del Paso 1 mostró una ruta o capa que el perfil no refleja, es una inconsistencia real: corregí el perfil.

---

## Paso 5 — Aprobación

> **🚫 STOP — Esperá la respuesta del usuario.**
>
> ```
> ✅ Proyecto adaptado
>
> Perfil:  .claude/skills/implement-us/customizations/{slug}-custom.json
> Guía:    .claude/skills/implement-us/guides/{slug}-custom.md
> Config:  .claude/config.json (profile: {slug}-custom)
> Contexto: docs/plans/PROJECT-CONTEXT.md
> Diferencias con {perfil base}: {resumen en 3 líneas}
> ```
>
> Respondé:
> - **[aprobar]** para dar la adaptación por terminada
> - **[ajustar {indicación}]** para corregir el perfil, la guía o el contexto
> - **[rechazar]** para volver al Paso 1 o 2

Solo **[aprobar]** cierra. Tras aprobar, informá: "Próximo paso: `/implement-us` con tu primera Historia de Usuario."

---

## ✅ Checklist de salida

- [ ] El diagnóstico relevó estructura, tests y convenciones sin asumir nada de la conversación
- [ ] Solo se preguntó lo que el diagnóstico no pudo inferir
- [ ] `{slug}-custom.json` existe, difiere del perfil base y su `design_guide` apunta a `{slug}-custom.md`
- [ ] La guía describe reglas verificadas en el código real
- [ ] `.claude/config.json` tiene `profile: "{slug}-custom"`
- [ ] `docs/plans/PROJECT-CONTEXT.md` documenta las decisiones
- [ ] `validate-setup.py --profile {slug}-custom` termina sin errores
- [ ] El usuario respondió **[aprobar]**

---

## 📖 Referencia: por qué no se editan los perfiles bundleados

Los perfiles de `customizations/` y las guías de `guides/` son la referencia del Dev Kit. Editarlos en el lugar se pierde en la próxima actualización (el instalador puede resincronizar `skills/`) y contamina la plantilla con decisiones de un solo proyecto. Por eso `/adapt-project` copia a un nombre nuevo y apunta `.claude/config.json` ahí.
