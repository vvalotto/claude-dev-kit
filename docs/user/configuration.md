# Referencia de Configuración

**Última Actualización:** 2026-12-23
**Audiencia:** Usuario avanzado / desarrollador

Qué se configura, dónde y quién lo lee. Hay cuatro lugares; en ninguno hay interruptores para activar o desactivar fases.

| Dónde | Qué define | Lo escribe |
|-------|------------|------------|
| `.claude/config.json` | Perfil activo (`profile`) | El instalador o `/adapt-project` |
| `pyproject.toml` del proyecto | **Umbrales de calidad** y herramientas | La Fase 0, con tu confirmación |
| `.claude/skills/implement-us/customizations/{perfil}.json` | Estructura de componentes, tests y valores sugeridos | El kit, o `/adapt-project` para un perfil custom |
| `docs/plans/{US_ID}-context.md` | Decisiones de una US (BDD, fases, arquitectura) | La Fase 0 |

---

## `.claude/config.json`

```json
{
  "version": "<versión del kit instalado>",
  "profile": "fastapi-rest",
  "profile_name": "FastAPI REST",
  "architecture_pattern": "layered",
  "test_framework": "pytest"
}
```

La única clave que leen las fases es **`profile`**: el nombre del archivo de `customizations/` sin `.json`. Si falta, la Fase 0 pregunta cuál usar y lo registra. Para cambiar de perfil, editá esa clave (el archivo debe existir; se verifica con `python .claude/scripts/validate-setup.py --profile {nombre}`).

---

## Umbrales de calidad (`pyproject.toml`)

Los umbrales **viven en el proyecto**, no en el kit. Los perfiles solo los *sugieren*: la Fase 0 los propone y los escribe con tu confirmación. La Fase 7 los lee de acá:

| Umbral | Con CodeGuard | Con `pylint` y `radon` |
|--------|---------------|------------------------|
| Nota mínima de pylint | `[tool.codeguard]` → `min_pylint_score` | `[tool.pylint.main]` → `fail-under` |
| Complejidad ciclomática máxima por función | `[tool.codeguard]` → `max_cyclomatic_complexity` | `[tool.claude-dev-kit.quality-gates]` → `cc_max` |
| Índice de mantenibilidad mínimo (opcional) | no se usa | `[tool.claude-dev-kit.quality-gates]` → `mi_min` |
| Cobertura mínima | `[tool.coverage.report]` → `fail_under` | `[tool.coverage.report]` → `fail_under` |

```toml
[tool.pylint.main]
fail-under = 8.0

[tool.claude-dev-kit.quality-gates]
cc_max = 10
mi_min = 20

[tool.coverage.report]
fail_under = 90
```

Un umbral no se relaja para que una fase pase. Si una métrica no aplica a un componente, lo decidís vos con `[aceptar excepción {métrica}: {motivo}]`; queda registrado en el informe de calidad y en el reporte final.

---

## Perfil (`customizations/{perfil}.json`)

| Clave | Para qué |
|-------|----------|
| `profile_metadata` | Nombre (igual al archivo), descripción, perfil base |
| `variables` | Patrón de arquitectura, tipos de componente, rutas base |
| `component_structure` | Rutas y archivos de cada tipo de componente |
| `test_framework_config` | Runner, plugins, fixtures, estructura de tests y marcadores de pytest |
| `quality_gates` | Valores **sugeridos** (`pylint.min_score`, `cyclomatic_complexity.max_per_function`, `maintainability_index.min_score`, `coverage.min_percent`) |
| `design_guide` | Guía de diseño (`guides/{perfil}.md`): clases base, reglas de dependencias, anti-patrones |
| `bdd_config` | Runner y templates de BDD |
| `snippets` | Bloques por stack para los templates (ver [templates](../../templates/README.md)) |

Los perfiles bundleados son referencia: no se editan. Para adaptarlos a tu proyecto, `/adapt-project` genera `{slug}-custom.json` y su guía. Ver [Guía de Personalización](customization.md).

---

## Contexto de la US

`docs/plans/{US_ID}-context.md` guarda lo decidido en la Fase 0, en un encabezado YAML: `profile`, `architecture_pattern`, `architecture_doc`, `bdd` y `phases` (lista final de fases a ejecutar), `codeguard` y `thresholds` (siempre `pyproject.toml`). Se valida con `validate-setup.py --context {US_ID}`.

---

## Otras fuentes

| Qué | Dónde |
|-----|-------|
| Documento de arquitectura del proyecto | Lo detecta la Fase 0; manda sobre el perfil |
| Contexto del proyecto | `docs/plans/PROJECT-CONTEXT.md` (lo genera `/adapt-project`); manda sobre el perfil |
| Tracking | `.claude/tracking/{US_ID}-tracking.json` (solo tiempos reales; no hay estimaciones) |

El tracking no tiene opciones de configuración: arranca en la Fase 0 y se controla con `/track-pause`, `/track-resume`, `/track-status`, `/track-report` y `/track-history`.
