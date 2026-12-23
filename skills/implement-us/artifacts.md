# Mapa de Artefactos — implement-us

Fuente de verdad de las **rutas** que el skill `/implement-us` lee y escribe. Las fases y el orquestador citan este mapa en vez de definir rutas por su cuenta. Si una ruta cambia, se cambia acá.

---

## Estructura

```
{PROJECT_ROOT}/
├── pyproject.toml                      # umbrales de calidad y configuración de herramientas (entrada, no artefacto)
├── CHANGELOG.md  README.md             # Fase 8
├── {architecture_doc}                  # documento de arquitectura del proyecto (ruta en el contexto)
├── docs/
│   ├── plans/
│   │   ├── PROJECT-CONTEXT.md          # opcional, de /adapt-project
│   │   ├── {US_ID}-us.md               # copia de la HU cuando la fuente es externa
│   │   ├── {US_ID}-context.md
│   │   ├── {US_ID}-plan.md
│   │   └── {US_ID}-test-design.md
│   └── reports/{US_ID}-report.md
├── tests/
│   ├── features/{US_ID}-{slug}.feature
│   ├── step_defs/test_{slug}_steps.py
│   ├── unit/   integration/            # estructura interna según el perfil
├── reports/bdd-results.xml             # JUnit de la Fase 6 (transitorio)
├── quality/reports/{US_ID}-quality.json
└── .claude/tracking/{US_ID}-tracking.json
```

El código de producción lo ubica el perfil (`component_structure`) y lo lista el plan.

---

## Tabla de artefactos

| Artefacto | Ruta | Lo produce | Lo consume | Se verifica con |
|-----------|------|-----------|------------|-----------------|
| Contexto de proyecto (opcional) | `docs/plans/PROJECT-CONTEXT.md` | `/adapt-project` (una vez) | Fase 0 | — |
| HU externa | `docs/plans/{US_ID}-us.md` | Fase 0 | Fases 1, 2 | `--context` (`us_file` existe) |
| Contexto de la US | `docs/plans/{US_ID}-context.md` | Fase 0 | Fases 1–9 | `--context {US_ID}` |
| Feature BDD | `tests/features/{US_ID}-{slug}.feature` | Fase 1 | Fases 6, 9 | `--feature {US_ID} --criteria {M}` |
| Plan | `docs/plans/{US_ID}-plan.md` | Fase 2 | Fases 3–9 | `--plan {US_ID} --criteria {M}` (`--complete` desde la Fase 3) |
| Diseño de tests | `docs/plans/{US_ID}-test-design.md` | Fases 1, 3, 4, 5 | Fases 4, 5, 6, 9 | `--edges {US_ID} --check` (sección Integración) |
| Código de producción | según el perfil | Fase 3 | Fases 4–9 | `--plan {US_ID} --complete` |
| Tests unitarios | `tests/unit/…` | Fases 3 (caja negra) y 4 (caja blanca) | Fases 7, 9 | `pytest` |
| Tests de integración | `tests/integration/…` | Fase 5 | Fases 7, 9 | `pytest` |
| Steps BDD | `tests/step_defs/test_{slug}_steps.py` | Fase 6 | Fase 6 | `--bdd-results {US_ID}` |
| JUnit de BDD | `reports/bdd-results.xml` | Fase 6 | Fases 6, 9 | `--bdd-results {US_ID}` |
| Informe de calidad | `quality/reports/{US_ID}-quality.json` | Fase 7 (script) | Fases 8, 9 | `--quality {US_ID}` |
| Documentación | `CHANGELOG.md`, `README.md`, `architecture_doc` | Fase 8 | — | `--docs {US_ID}` |
| Reporte final | `docs/reports/{US_ID}-report.md` | Fase 9 (script + agente) | — (entrega) | `--report {US_ID} --check` |
| Tracking | `.claude/tracking/{US_ID}-tracking.json` | `tracker_cli.py` (Fase 0 en adelante) | Fase 9 | `tracker_cli.py status` |

`validate-setup.py` se invoca como `python .claude/scripts/validate-setup.py {modo}`. `{M}` es la cantidad de criterios de aceptación de la HU.

---

## Detalle de los artefactos

### `{US_ID}-context.md`
Encabezado YAML plano (lo valida `--context`): `us_id`, `us_title`, `us_points`, `us_priority`, `us_file`, `hu_source`, `hu_type`, `bdd`, `phases` (lista de fases a ejecutar; el orquestador salta las demás), `profile`, `architecture_pattern`, `architecture_doc`, `architecture_match`, `project_context`, `codeguard` (la puerta de calidad usa CodeGuard) y `thresholds` (siempre `pyproject.toml`). Después del encabezado, notas de las decisiones.

### `{US_ID}-plan.md`
Tareas `- [ ] T{n} — Nombre (tipo)`, un checkbox por componente. Cada tarea declara `Cubre: ACn` y `Contrato:` (firmas públicas, o `ninguno — motivo`), con sus archivos como subitems. La Fase 3 marca las tareas; el plan no se modifica después (el estado final está en los checkboxes).

### `{US_ID}-test-design.md`
Un solo archivo, con secciones que agregan fases distintas:

| Sección | La agrega | Contenido |
|---------|-----------|-----------|
| `## Verificación manual` | Fase 1 | Criterios solo-JavaScript: `ACn \| motivo \| cómo verificarlo` |
| `## T{n} — {nombre}` | Fase 3 | Casos de caja negra (particiones y límites) por método del contrato |
| `### Caja blanca` (dentro de cada tarea) | Fase 4 | Casos de ramas, excepciones y ciclos; los que pasan a integración |
| `## Integración` | Fase 5 | Una fila por dependencia entre módulos propios |

### `quality/reports/{US_ID}-quality.json`
Lo escribe `--quality`; el agente no lo edita. Campos: `us_id`, `fecha`, `herramienta` (`codeguard` o `metricas`), `fallback`, `archivos`, `metricas` (`pylint`, `cc_max`, `cc_promedio`, `mi_promedio`, `coverage`, `codeguard`), `umbrales` (`pylint_min`, `cc_max`, `mi_min`, `coverage_min`), `hallazgos`, `advertencias`, `excepciones`, `estado` (`APROBADO` / `RECHAZADO`) y `observaciones`. Una métrica que la herramienta no mide queda ausente o `null`.

### `docs/reports/{US_ID}-report.md`
Lo genera `--report` desde los artefactos anteriores; el agente completa solo cuatro secciones marcadas (resumen, deuda técnica, próximos pasos, lecciones).

---

## Entradas de configuración

| Qué | Dónde |
|-----|-------|
| Umbrales de calidad | `pyproject.toml`: `[tool.pylint.main] fail-under`, `[tool.coverage.report] fail_under`, `[tool.claude-dev-kit.quality-gates] cc_max / mi_min`; con CodeGuard, `[tool.codeguard]` |
| Cobertura de ramas | `pyproject.toml`: `[tool.coverage.run] branch = true` |
| Fuentes del proyecto (arquitectura) | `pyproject.toml`: `[tool.claude-dev-kit.sources]` |
| Perfil activo | `.claude/config.json` (`profile`) y `.claude/skills/implement-us/customizations/{perfil}.json` |
| Guía de diseño del perfil | `.claude/skills/implement-us/guides/{perfil}.md` |

---

**Referenciado por:** `skill.md` y todos los archivos de fase.
**Mantenimiento:** actualizar este archivo cuando una fase cree, mueva o deje de usar un artefacto.
