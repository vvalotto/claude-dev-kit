# Registro de Cambios

Todos los cambios notables de Claude Dev Kit se documentan en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
y este proyecto adhiere a [Versionado Semántico](https://semver.org/spec/v2.0.0.html).

## [Sin publicar]

### Agregado

- Colección de divulgación en `docs/divulgacion/pdf/`: doce PDFs que explican el método, sus fases, sus perfiles y sus artefactos.

### Cambiado

- **Proyectos de `examples/code/`:** los seis que no cumplían la guía de diseño de su perfil se
  reorganizaron y ahora pasan sus controles ("Cómo verificar"). `suscripciones-clean-arch` ya la cumplía.
  - `fastapi-todo-api`: base SQLite con migraciones de Alembic, repositorio, paginación y rutas en `/api/v1/tasks`.
  - `flask-contacts-api`: dominio separado del almacenamiento, repositorio en memoria o JSON, `PATCH` y rutas en `/api/contacts`.
  - `flask-blog-app`: la aplicación web consume un backend por HTTP; se incluye uno de demostración.
  - `csv-tool`: paquete `src/csvtool/` instalable, con API pública y funciones puras. Los comandos son los mismos; la API de Python cambia.
  - `pyqt-calculator`: la lógica pasa a `app/dominio/`, y el panel se crea con una Factory.
  - `reservas-hexagonal`: `bootstrap.py` une las capas; el router ya no importa dominio ni infraestructura.
- Los tutoriales de FastAPI, Flask (dos), Python genérico y PyQt se reescribieron, más cortos, con el
  pipeline vigente y código tomado de los proyectos. Los planes de esos ejemplos usan el formato v2.

### Corregido

- `flask-blog-app`: el contenido de los posts se mostraba sin escapar (permitía inyectar JavaScript), el
  formulario de eliminar no llevaba token CSRF y los escenarios BDD nunca se ejecutaban.
- `csv-tool`: `stats` se cortaba con filas incompletas y `filter` perdía las comillas de los valores con comas.
- `pyqt-calculator`: escribir un punto después de una operación cerraba la cuenta con un error, y `0.1 + 0.2` no daba `0.3`.
- `validate-setup.py --plan` ya no toma como placeholder el parámetro de una ruta web (`/reservas/{id}`).
- `validate-setup.py --report` muestra una fila por escenario y cuenta escenarios; antes agrupaba por
  criterio y un criterio con dos escenarios figuraba como uno.
- La Fase 0 y `skill.md` coinciden en cómo se retoma una US: decide el tracking, y los artefactos solo
  orientan cuando no hay tracking o no coincide con ellos.

---

## [2.0.0] - 2026-12-23

Refactor del pipeline `/implement-us`. **Cambia formatos de
artefactos y de perfiles: los proyectos con una instalación anterior deben reinstalar el kit** y, si
tienen un perfil custom, volver a correr `/adapt-project`.

### Cambiado (incompatible)

- **Python 3.10 o superior** (antes 3.8/3.9 según el documento). `validate-setup.py --edges` usa `sys.stdlib_module_names`, que existe desde 3.10.
- **Aprobación:** un solo vocabulario, `aprobar` / `ajustar` / `rechazar`, y una aprobación por fase
  (la Fase 0 no tiene; la Fase 3 aprueba por componente). Convención en `conventions.md`.
- **Orquestador (`skill.md`):** reescrito (347 → 125 líneas). Retoma por tracking, vuelve a una fase
  anterior repitiendo hasta la que falló, y lee `phases` del contexto. Se elimina `--skip-bdd`: BDD se
  decide en la Fase 0 (`bdd: false` y `phases` en el contexto).
- **Fases 0 a 9 reescritas.** El plan define *qué* y el perfil con su guía de diseño define *cómo*.
  Modelo de tests: caja negra antes del código (Fase 3), caja blanca y cobertura de ramas (Fase 4),
  integración por arista de dependencia (Fase 5), BDD con `scenarios()` y cruce con JUnit (Fase 6).
- **Quality gates (Fase 7):** miden solo los archivos del plan; CodeGuard primera opción, `pylint` y
  `radon` como respaldo; los umbrales viven en `pyproject.toml` y los perfiles solo los sugieren.
  Excepciones únicamente con `[aceptar excepción {métrica}: {motivo}]`.
- **Contexto de la US** con encabezado YAML validable (`--context`); sin la clave `thresholds`.
- **Perfiles y `config.json`:** `quality_gates` reducido a valores sugeridos; se eliminan `phases`,
  `tracking`, `git_config`, `documentation_config`, las variables `base_class`, `domain_context` y
  `project_root`, y los snippets `architecture_code_blocks`, `manual_testing_specifics` y
  `test_signals_class`. Cada perfil apunta a su guía con `design_guide`.
- **Tracking:** se eliminan estimaciones y varianza (`start-task` ya no recibe minutos; `/track-report`,
  `/track-status` y `/track-history` muestran solo tiempo real). `end-phase` cierra la entrada más
  reciente de la fase y `start-phase` sobre una fase abierta la continúa. `status` lista las fases
  completadas. Los JSON anteriores siguen cargando.
- **Reporte final:** un solo template; los hechos los genera `validate-setup.py --report` y el agente
  completa cuatro secciones.
- `adapt-project`: copia y adapta también la guía de diseño, adapta `test_framework_config`, valida con
  `--profile` y pide aprobación; al actualizar renombra lo anterior a `.prev`.
- `flask-rest`: la interfaz ABC del repositorio pasa a `general/{feature}/` (antes, como en
  `app_termostato`, junto a los datos).
- Documentación: `docs/skills/implement-us/phase-N.md` son resúmenes que enlazan a la fase real;
  se reescriben `configuration.md` y `customization.md` (describían opciones inexistentes).

### Agregado

- `scripts/validate-setup.py`: modos `--tools`, `--context`, `--feature`, `--plan` (`--complete`),
  `--edges` (`--check`), `--bdd-results`, `--quality` (`--accept`), `--docs`, `--report` (`--check`) y
  `--profile`.
- Guías de diseño por perfil en `skills/implement-us/guides/`.
- Los skills `/track-*` ahora se instalan (estaban fuera de `skills/`, así que el instalador no los copiaba).

### Corregido

- El instalador ejecuta de verdad la validación post-instalación (era un stub que buscaba el script en
  una ruta inexistente) y valida `skill.md` (antes `SKILL.md`, que falla donde se distinguen mayúsculas).
- El instalador ya no copia a los proyectos los README del kit ni `__pycache__`.

### Eliminado

- `--skip-bdd`, `tracking/track.py` (CLI legado), `tests/manual/`, estimaciones y varianza del tracking.
- `variables` del `.claude/config.json` generado por el instalador (nadie las leía) y los diagramas SVG y el pptx de `docs/` que ningún documento referenciaba (siguen en el historial de git).
- Archivados (no borrados): planes y briefs de `docs/mejoras/` en `docs/mejoras/archivo/`, tickets de la
  v1.x en `gestion/archivo/`.

---

## [1.8.0] - 2026-11-18

### Cambiado

- **Estimaciones de tiempo eliminadas del skill `implement-us`.** El tracking registra solo
  tiempo real. Fases 3, 8 y 9, `skill.md`, `config.json`, `artifacts.md`, las plantillas
  (`templates/planning`, `templates/reporting`) y los docs ya no piden tiempo estimado ni
  varianza. Las Fases 8 y 9 indican cómo obtener el tiempo real (`tracker_cli.py status` y
  `timeline.effective_seconds` / `phases[].elapsed_seconds` del JSON de tracking).
- `tracking/tracker_cli.py`: el parámetro `estimated_minutes` de `start-task` es opcional
  (default 0). Se agregaron 3 tests.
- Fase 7: el criterio de complejidad es el **máximo por función** (`cc_max` en `quality.json`),
  no el promedio. La Fase 9 muestra `cc_max` en el reporte.
- Fase 7: los umbrales se leen del `config.json` base combinado con el perfil activo (el perfil
  tiene prioridad); antes fallaba con `generic-python`, que hereda `quality_gates`. Si ningún
  nivel define `maintainability_index`, MI no es gate y el reporte muestra N/A.
- `templates/planning/implementation-plan.md`: sin secciones de tests ni quality gates,
  coherente con la Fase 2.
- Fases 1, 2 y 3: cubren los perfiles BC-first y Flask Webapp (templates BDD, componentes por
  patrón, verificación de imports).

### Arreglado

- `skill.md`, `conventions.md` y docs referenciaban `track.py`/`end-tracking`; ahora usan los
  subcomandos reales de `tracker_cli.py` (`end`). `track.py` queda como CLI legado. Cierra #61.
- `/track-pause`, `/track-resume` y `/track-status` creaban un `TimeTracker` vacío y podían
  pisar fases y pausas existentes; ahora cargan el estado con `TimeTracker.from_json`. Cierra #63.
- Fase 3: eliminada la contradicción sobre ejecutar tests (no se ejecutan; solo sintaxis e
  imports) y definidos los parámetros de `start-task`.
- Fase 6: los comandos de CI/CD ejecutan `tests/step_defs/` (antes `tests/features/`, que no
  ejecuta escenarios) e indican los plugins requeridos.
- Fase 7: el ejemplo de CI/CD usa los umbrales del perfil en vez de valores fijos.
- Fase 0: `pytest.ini` aclarado (`testpaths = tests` es intencional) y `context.md` remite a
  `artifacts.md` en vez de copiar las rutas.
- `install/installer.py`: el ejemplo de `--help` usaba el perfil inexistente `django-mvt`;
  la lista de perfiles y la ayuda de `--profile` ahora incluyen los 7. Se eliminó la clave
  sin uso `profile_selection` de `install/config.json`.
- `skills/implement-us/README.md` y `skill.md` documentan los 7 perfiles.
- `.claude/skills/track-*`: carga de estado corregida (ver #63).

### Documentación

- `docs/mejoras/hallazgos.md`: auditoría completa de las fases 0-9 y archivos genéricos
  (61 de 64 hallazgos originales ya resueltos; 3 vigentes y 9 nuevos corregidos). Cierra #62.
- Se incorporaron `docs/examples/diagramas-componentes-ejemplos.md`, `docs/examples/diagramas/`
  y `docs/presentaciones/` (material pendiente de revisión).

---

## [1.7.0] - 2026-09-05

### Agregado

- `examples/code/reservas-hexagonal/`: proyecto de ejemplo funcional para el perfil
  `hexagonal-ddd-bc` (dominio Reservas) — BC completo (`domain → application →
  infrastructure → api`), 39 tests (unitarios + integración + BDD), Pylint 9.60/10,
  coverage 100% en `domain/`+`application/` (umbral 90%). Tutorial narrativo en
  `docs/examples/hexagonal-ddd-bc-project.md`. Cierra #59.
- `examples/code/suscripciones-clean-arch/`: proyecto de ejemplo funcional para el perfil
  `clean-architecture-bc` (dominio Suscripciones) — BC completo (`entities → use_cases →
  interface_adapters → frameworks`), 25 tests (unitarios + integración + BDD), Pylint
  9.67/10, coverage 100% en `entities/`+`use_cases/` (umbral 90%). Tutorial narrativo en
  `docs/examples/clean-architecture-bc-project.md`. Cierra #60.

### Mejorado

- `install/installer.py`: `generate_claude_md()` ahora agrega, para los perfiles BC-first
  (`hexagonal-ddd-bc`, `clean-architecture-bc`), una sección "Capas y Orden de
  Implementación" con la tabla de capas, el `implementation_order` obligatorio y la regla
  de dependencia — leídos directamente de `customizations/{perfil}.json` (fuente real que
  ya usa `implement-us` en runtime) vía el nuevo método `load_bc_first_layers()`, sin
  duplicar esa información en `install/config.json`. Los otros 5 perfiles no se ven
  afectados. Cierra #57.

### Arreglado

- `templates/bdd/`: creados los 5 templates BDD referenciados por `bdd_config` pero
  inexistentes en disco — `steps.py` (genérico, referenciado desde `config.json` base),
  `pyqt-scenario.feature` y `pyqt-steps.py` (perfil `pyqt-mvc`), `api-scenario.feature` y
  `api-steps.py` (perfil `fastapi-rest`). Un agente ejecutando Fase 1 o Fase 6 con alguno de
  estos perfiles podía intentar leer un archivo inexistente. Se auditó `feature_template` en
  `flask-webapp.json`: es una clave homónima pero de un concepto distinto (template HTML de
  componente), no una referencia BDD colgante — no requirió cambios. Cierra #58.
- `templates/testing/test-integration.py.tpl`: mismo patrón de bug detectado al auditar el
  resto de `_template`/`output_template` del repo — Fase 5 declaraba en `config.json` un
  `output_template` inexistente (`test-integration.py`, sin `.tpl`) y ni siquiera lo
  instruía leer (a diferencia de Fase 4, que sí lee su template). Se creó el template
  siguiendo la convención de `test-unit.py.tpl`, se corrigió la extensión en `config.json`
  y se agregó la instrucción de lectura en `phase-5-integration-tests.md`.

---

## [1.6.0] - 2026-08-31

### Agregado

- Instalador (`--profile`): registrados los perfiles `hexagonal-ddd-bc` y `clean-architecture-bc`
  en `install/config.json`, alcance mínimo — usan el mismo modelo plano de los otros 5 perfiles
  (`architecture_pattern`, `test_framework`, `component_types`, `patterns`, `variables`). El
  `CLAUDE.md` autogenerado para estos 2 perfiles lista tipos de componente y patrones sin capas
  ni `implementation_order` (esa información completa sigue viviendo en
  `customizations/{perfil}.json`, que es lo que `implement-us` realmente lee en runtime — el
  `CLAUDE.md` generado es solo referencia inicial). Sin cambios en `install/installer.py`: ambas
  funciones (`merge_configs`, `generate_claude_md`) ya eran genéricas. Cierra #56.

### Documentación

- Barrido completo de `docs/user/` e `install/README.md` para reflejar los 7 perfiles
  instalables: secciones nuevas en `install/README.md`, transcripción del menú interactivo del
  instalador actualizada (`docs/user/getting-started.md`, `docs/user/installation.md`), tabla de
  perfiles y valores válidos de `profile` (`docs/user/customization.md`,
  `docs/user/configuration.md`).

---

## [1.5.0] - 2026-08-31

### Agregado

- Nuevo perfil `clean-architecture-bc` en `customizations/`: Clean Architecture (Uncle Bob)
  organizada por Bounded Context, capas `entities → use_cases → interface_adapters → frameworks`,
  componentes `Entity`, `Port`, `UseCase`, `Repository`, `Gateway`, `Controller`. Target stack:
  FastAPI + SQLAlchemy async + PostgreSQL. Cierra #55.

- Nuevo skill `/adapt-project` (`skills/adapt-project/skill.md`): calibra `implement-us` a
  proyectos cuya arquitectura real no encaja con ningún perfil bundleado. Diagnostica la
  estructura del proyecto y herramientas de calidad presentes, hace preguntas guiadas solo sobre
  lo no inferible, y genera un perfil custom (`customizations/{project_slug}-custom.json`, nunca
  sobrescribe un perfil bundleado) + `.claude/config.json` calibrado + `docs/plans/PROJECT-CONTEXT.md`
  con el diagnóstico y las discrepancias detectadas. Se corre una sola vez por proyecto, antes de
  la primera US. Fase 0 de `implement-us` ahora lee `PROJECT-CONTEXT.md` si existe. Cierra #41.

### Corregido

- Renombrado `templates/testing/test-unit.py` a `templates/testing/test-unit.py.tpl` para que los
  linters de pre-commit (black, ruff, isort) del proyecto consumidor no intenten parsear el
  template como Python válido — sus placeholders (`{MODULE_PATH}`, `{CLASS_NAME}`, etc.) no son
  sintaxis Python. Cierra #52.

- Docs de fase (`phase-0`, `phase-2`, `phase-3`, `phase-4`, `phase-7`) ya no hardcodean el nombre
  de un perfil específico (`hexagonal-ddd-bc`) en su lógica condicional, ni leen los umbrales de
  quality gates / rutas de tests desde `.claude/skills/implement-us/config.json` (el config base
  genérico, igual para todo proyecto). Ahora:
  - Fase 0 determina y registra el perfil activo (`{PROFILE}`) leyendo `.claude/config.json` →
    `profile`, validando que exista `customizations/{PROFILE}.json`.
  - Las fases siguientes leen umbrales, rutas de componentes y flags como `implementation_order`
    o `quality_gates.codeguard.enabled` desde `customizations/{PROFILE}.json`, no de un perfil
    hardcodeado.
  - Corregida además la clave `quality_gates.coverage_threshold` (no existía) por
    `quality_gates.coverage.min_percent` en Fase 4.
  Cierra #54.

- Fase 7 acota `codeguard` a los archivos `.py` modificados/agregados por la US respecto a la
  rama base (`git diff` contra `develop`/`main`), en vez de correr sobre todo `src/{bc}/`. Evita
  que deuda preexistente en código no tocado por la US aparezca en su reporte de quality gates —
  esa deuda sigue visible en DesignReviewer al cierre de Incremento. El gate de coverage no se
  modifica: sigue midiendo sobre el componente completo. Actualizado también `quality_gates.codeguard.command`
  en los perfiles `hexagonal-ddd-bc` y `clean-architecture-bc`. Cierra #53.

---

## [1.4.1] - 2026-05-18

### Agregado

#### CLI de tracking (`tracker_cli.py`) — PR B, cierra #42 #45

- Nuevo `tracking/tracker_cli.py`: wrapper bash-callable para `TimeTracker` con 7 subcomandos:
  `init`, `start-phase`, `end-phase`, `start-task`, `end-task`, `status`, `end`
- `TimeTracker.load(us_id)`: nuevo classmethod que carga un tracker por ID sin conocer la ruta física
- Validación de trackers activos múltiples: error claro con lista de IDs si hay más de uno activo
- 27 nuevos tests en `tests/test_tracker_cli.py` (ciclo completo, casos de error, prefijos no-US)

### Corregido

#### Instalador — PR A, cierra #38 #39 #40

- Eliminada dependencia de `pyyaml`; configuración migrada a `install/config.json` (stdlib pura)
- Manejo de `EOFError` en stdin no interactivo (`--force` para sobrescribir, `--profile` para perfil)
- Documentación de troubleshooting en `install/README.md`: EOFError, ModuleNotFoundError (pyyaml), uv/venv sin pip

#### Tracking — glob de trackers — PR B, cierra #45

- Corrección de `glob`: usa `*-tracking.json` en lugar de `US-*-tracking.json`; soporta cualquier prefijo (INC-, TEC-, etc.)

#### Pipeline de fases — PR C, cierra #43 #44

- Fases 0–9 migradas de `track.py` a `tracker_cli.py` (módulo anterior eliminado)
- Fase 0: agrega comando `init` previo a `start-phase` para inicializar el tracker
- Fase 3: corregido formato de `start-task` y `end-task` con argumentos explícitos (`task_id task_name task_type estimated_minutes`)
- Fase 9: `end-tracking` → `end` (subcomando correcto de `tracker_cli.py`)
- Fase 7: gate ejecutable `ls quality/reports/{US_ID}-quality.json` antes de cerrar tracking
- Fase 9: gate ejecutable `ls docs/reports/{US_ID}-report.md` antes de cerrar tracking

---

## [1.4.0] - 2026-04-09

### Agregado

#### Perfil `hexagonal-ddd-bc` para el skill `implement-us`

- Nuevo perfil de customización `skills/implement-us/customizations/hexagonal-ddd-bc.json`
  para proyectos con arquitectura hexagonal + DDD + BC-first (Bounded Context first)
- Cubre los 8 tipos de componentes DDD: AggregateRoot, ValueObject, DomainEvent,
  Port, CommandHandler, QueryHandler, Repository, ApiRouter
- Define `implementation_order` explícito (VOs → Events → Aggregate → Ports →
  CommandHandlers → QueryHandlers → Repositories → ApiRouter)
- Integrado con `codeguard` como orquestador de quality gates (no radon directo)
- Cierra issue #46

#### Anotaciones en fases para arquitectura hexagonal

- `phase-3-implementation.md`: nota sobre el orden de implementación obligatorio
  para BCs DDD
- `phase-7-quality-gates.md`: nota sobre uso de `codeguard` en lugar de `radon`
  directo cuando el perfil activo es `hexagonal-ddd-bc`

---

## [1.3.0] - 2026-02-27

### Corregido

#### Skill `implement-us` — Correcciones sistemáticas post-análisis (42 hallazgos v1.2 + 24 discrepancias v1.3)

**Archivos de configuración (`config.json`)**
- Corregida clave `steps_path`: `"tests/features/steps/"` → `"tests/step_defs/"` (alineada con convención real)
- Corregida clave `test_path`: `"tests/"` → incluye subdirectorios `unit/` e `integration/` según fase
- Eliminadas referencias residuales a Django de `variables.*.examples` en todos los campos

**`skill.md`**
- Documentado subcomando `end-tracking` del CLI de tracking (antes ausente, causaba fallo en Fase 9)
- Eliminadas referencias a Django de ejemplos de perfil

**Fases 0–9** (correcciones aplicadas sobre todas las fases):
- **Fase 0:** Clarificados valores por defecto para `.pylintrc` y `pytest.ini`; agregado campo `skip_bdd` al template de `context.md`; eliminadas rutas BDD hardcodeadas (reemplazadas por referencias a `artifacts.md`)
- **Fase 1:** Clarificada forma de usar el template BDD y convención de nombres del feature file (`{US_ID}-{nombre}.feature`); unificada ruta canónica `tests/features/` en todos los puntos del archivo
- **Fase 2:** Clarificada ruta de output del plan (`docs/plans/{US_ID}-plan.md`) en el template; establecida prioridad explícita entre template externo y template embebido
- **Fase 3:** Agregada verificación de flag `--skip-bdd` antes de referencias a feature files; agregada instrucción de leer `component_structure` del perfil activo
- **Fase 4:** Ruta de tests unitarios leída desde `config.json` en lugar de hardcodeada como `tests/unit/`
- **Fase 5:** Ajustada precondición: verifica que no existan tests de integración previos antes de crear
- **Fase 6:** Clarificado uso de `bdd_config.steps_template` del perfil activo
- **Fase 7:** Corregidos umbrales hardcodeados en script Python de quality gates; umbrales ahora leídos desde `quality_gates` del perfil activo
- **Fase 8:** Eliminada referencia a `python manage.py generate_swagger` (Django) de la sección de automatización
- **Fase 9:** Agregado mapeo explícito de `quality.json → umbrales` para rellenar templates de reporte

**`artifacts.md`, `conventions.md`**
- Rutas BDD corregidas: `docs/bdd/` → `tests/features/` en toda la documentación de artefactos
- Eliminadas referencias a Django de ejemplos de rutas

---

## [1.1.0] - 2026-02-24

### Agregado

#### Skill `implement-us` — Nuevos archivos de referencia
- `skills/implement-us/artifacts.md` — Mapa centralizado de artefactos: rutas canónicas, fase generadora y fases consumidoras de cada output del skill
- `skills/implement-us/conventions.md` — Convención estructural para archivos de fase: secciones imperativas (`🔴 Acción Requerida`), secciones de referencia (`📖 Referencia`), checklists de salida y bloques STOP

### Modificado

#### Skill `implement-us` — Mejoras de robustez y reproducibilidad (v1.1)

**Fase 0 — Validación de Contexto**
- Verificación fail-fast de herramientas requeridas al inicio: pylint, radon, pytest, pytest-bdd; el proceso se detiene si alguna falta
- Clasificación automática del tipo de HU (nueva funcionalidad, refactorización, corrección de bug, etc.) con decisión automática sobre si aplica BDD
- Generación de `docs/plans/{US_ID}-context.md` con decisiones de ejecución, rutas de artefactos y umbrales de calidad del perfil activo

**Tracking — Todas las fases**
- Instrucciones de tracking (inicio/cierre de fase) reescritas como directivas bash imperativas en secciones `🔴 Acción Requerida`; se eliminaron los bloques de código Python que el agente interpretaba como documentación y no ejecutaba
- Estimaciones de duración humana (`Duración estimada: X minutos`) removidas de los encabezados de todas las fases (PRIN-001: las estimaciones humanas no producen varianza útil en ejecución por agente)

**Gates de entrada y checklists de salida — Todas las fases**
- Cada fase incluye ahora un gate de entrada que verifica la existencia de los artefactos requeridos de la fase anterior antes de comenzar
- Cada fase incluye un checklist de salida con condiciones verificables antes de avanzar a la siguiente fase

**Fase 2 — Plan de Implementación**
- Bloque STOP bloqueante antes de avanzar a Fase 3: el plan debe existir en disco y el usuario debe dar aprobación explícita

**Fase 3 — Implementación**
- Gate de entrada que verifica `context.md` y `plan.md` en disco antes de comenzar
- Instrucción imperativa de lectura del plan desde disco (no reconstruido desde contexto de sesión)
- Verificación de que cada tarea cubre al menos un criterio de aceptación de la HU

**Fase 9 — Reporte Final**
- Verificación de insumos al inicio (plan.md y quality.json deben existir en disco)
- Bloque STOP antes de cerrar tracking: el reporte debe existir en disco antes de finalizar

**Resiliencia — Protocolo de recuperación ante fallas**
- `skill.md`: sección "Manejo de Fallas" con protocolo general de 6 pasos; límite de 2 intentos autónomos antes de escalar al usuario
- Fases 4, 5, 6 y 7: protocolos específicos de qué hacer cuando la fase falla, con árbol de decisión del origen del fallo (implementación, escenario, step definition, quality gate específico)

---

## [1.0.0] - 2026-02-17

### Agregado

#### Sistema de Instalación
- Instalador multiplataforma (`install/installer.py`) compatible con Linux, macOS y Windows
- Configuración de instalación en YAML (`install/config.yaml`) con selección de perfil
- Validador post-instalación (`install/validate-setup.py`) con diagnósticos detallados
- Modo interactivo (selección guiada de perfil) y modo no interactivo (`--profile`, `--yes`, `--dry-run`, `--force`)
- Script wrapper para Unix/macOS (`install/install.sh`)

#### Skill `implement-us`
- Skill principal `implement-us` que guía paso a paso la implementación de historias de usuario en proyectos Python
- Arquitectura modular con un orquestador (`skill.md`) y 10 agentes de fase especializados (Fase 0–9):
  - Fase 0: Validación de Contexto
  - Fase 1: Generación de Escenarios BDD
  - Fase 2: Planificación de Implementación
  - Fase 3: Implementación
  - Fase 4: Tests Unitarios
  - Fase 5: Tests de Integración
  - Fase 6: Validación BDD
  - Fase 7: Quality Gates (Pylint, Complejidad Ciclomática, Índice de Mantenibilidad, Cobertura)
  - Fase 8: Documentación
  - Fase 9: Reporte Final
- 5 perfiles por stack tecnológico, cada uno con convenciones arquitectónicas y quality gates específicos:
  - `pyqt-mvc` — Aplicaciones de escritorio PyQt6 con arquitectura MVC
  - `fastapi-rest` — APIs REST con FastAPI, arquitectura en capas y async/await
  - `flask-rest` — APIs REST con Flask, arquitectura en capas (sync)
  - `flask-webapp` — Webapps fullstack con Flask, Jinja2 SSR y patrón BFF
  - `generic-python` — Proyectos Python genéricos (librerías, herramientas CLI, scripts, data science)
- Sistema de variables parametrizables (`{ARCHITECTURE_PATTERN}`, `{COMPONENT_TYPE}`, `{COMPONENT_PATH}`, etc.) que permite que una única definición de skill se adapte a cualquier stack
- Archivo de configuración base (`skills/implement-us/config.json`) con sistema de overrides por perfil

#### Sistema de Templates
- Template de escenarios BDD (`templates/bdd/bdd-scenario.feature`) en formato Gherkin
- Template de plan de implementación (`templates/planning/implementation-plan.md`) con desglose de tareas y estimaciones de tiempo
- Template de reporte final (`templates/reporting/implementation-report.md`) con métricas de calidad
- Template de tests unitarios (`templates/testing/test-unit.py`) con fixtures y tests parametrizados
- Biblioteca de snippets: 35 fragmentos de código organizados por tipo (modelo, vista, controlador, servicio, repositorio, test, config) × 5 perfiles

#### Sistema de Tracking de Tiempo
- Módulo core de tracking (`tracking/time_tracker.py`) con medición automática de tiempo por fase y tarea
- Módulo de reportes (`tracking/reports.py`) para análisis histórico
- 5 skills de tracking para Claude Code:
  - `/track-pause [motivo]` — Pausar tracking con motivo opcional
  - `/track-resume` — Reanudar tracking después de una pausa
  - `/track-status` — Ver estado actual del tracking
  - `/track-report [us_id]` — Generar reporte detallado de una historia de usuario
  - `/track-history [--last N]` — Ver historial de tracking
- Persistencia JSON en `.claude/tracking/{us_id}-tracking.json`
- Tracking de varianza: tiempo estimado vs. real por fase y tarea

#### Documentación
- Documentación de usuario (8 documentos, ~2.800 líneas):
  - Guía de inicio rápido — desde la clonación hasta el primer `/implement-us` en menos de 15 minutos
  - Guía de instalación detallada para todas las plataformas
  - Guía de personalización — perfiles, variables, creación de perfiles custom
  - Referencia de configuración — todas las opciones disponibles con ejemplos
  - Referencia del skill `implement-us` con todas las fases documentadas
  - Guía de usuario del sistema de tracking
  - Ejemplos de uso del tracking
  - Índice de documentación con navegación
- Documentación técnica para desarrolladores (5 documentos, ~1.900 líneas):
  - Guía para crear skills personalizados
  - Arquitectura del sistema de templates
  - Arquitectura del sistema de tracking
  - Documentación del sistema de memoria de sesiones
  - Plantilla de documento para contributors
- Workflow de GitHub Actions para sincronización automática a la Wiki (`.github/workflows/sync-wiki.yml`) — se activa en cada push a `main` y aplana la estructura de directorios a nombres PascalCase

#### Ejemplos de Código por Stack
Cinco proyectos completos y funcionales generados usando el propio framework, cada uno con escenarios BDD completos, tests unitarios, tests de integración y validación de quality gates:

- **PyQt6 MVC — Calculadora** (`examples/code/pyqt-calculator/`): Calculadora de escritorio con arquitectura MVC. 14 tests, 86% de cobertura. Tutorial completo en `docs/examples/pyqt-project.md`.
- **FastAPI REST — TODO API** (`examples/code/fastapi-todo-api/`): API REST asíncrona con arquitectura en capas e inyección de dependencias. 29 tests, 98% de cobertura. Tutorial completo en `docs/examples/fastapi-project.md`.
- **Flask REST — Contacts API** (`examples/code/flask-contacts-api/`): API REST sincrónica con patrones Repository + Mapper. 38 tests, 94% de cobertura. Tutorial completo en `docs/examples/flask-rest-api-project.md`.
- **Flask WebApp — Blog** (`examples/code/flask-blog-app/`): Aplicación web fullstack con patrón BFF y Server-Side Rendering. 43 tests, 99% de cobertura. Tutorial completo en `docs/examples/flask-webapp-project.md`.
- **Python Genérico CLI — CSV Tool** (`examples/code/csv-tool/`): Herramienta CLI de procesamiento de datos con pandas. 90 tests, 98% de cobertura. Tutorial completo en `docs/examples/generic-python.md`.

#### Suite de Tests del Framework
- Suite de tests completa del propio framework: 107 tests, 99% de cobertura global
- `tests/test_installer.py` (37 tests) — lógica del instalador, fusión de perfiles, validación, opciones CLI
- `tests/test_tracking.py` (38 tests) — tracking de tiempo, pausas, cálculo de varianza, persistencia JSON
- `tests/test_config_merge.py` (31 tests) — fusión de config base + perfil, resolución de variables
- Configuración compartida de pytest (`pytest.ini`) y fixtures (`tests/conftest.py`)

### Modificado

- Estado de la documentación actualizado de "en desarrollo" a "estable v1.0"
- Conjunto de perfiles del framework actualizado: eliminado `django-mvt`, agregados `flask-rest` y `flask-webapp` como perfiles listos para producción
- Workflow de sincronización con la Wiki actualizado con nombres PascalCase sin guiones ni extensión `.md` para plena compatibilidad con GitHub Wiki

### Corregido

- Links internos de documentación actualizados al nuevo formato PascalCase de la Wiki
- Referencias al perfil eliminado `django-mvt` corregidas en toda la documentación y READMEs
- Referencias a agentes de fase en `skill.md` actualizadas de marcadores provisionales a links correctos
- Conteo de fases inconsistente ("9 fases") corregido a "10 fases (Fase 0 a Fase 9)" en toda la documentación
- Links internos rotos en `install/README.md` que apuntaban a rutas inexistentes corregidos
- Directorio `docs/examples/` agregado al workflow de sync de la Wiki (estaba ausente en el workflow inicial)

### Eliminado

- Perfil `django-mvt` eliminado de `install/config.yaml` y `skills/implement-us/customizations/` — este perfil estaba planificado pero no fue implementado; usar `generic-python` como punto de partida para proyectos Django

---

[Sin publicar]: https://github.com/vvalotto/claude-dev-kit/compare/v1.8.0...HEAD
[1.8.0]: https://github.com/vvalotto/claude-dev-kit/compare/v1.7.0...v1.8.0
[1.7.0]: https://github.com/vvalotto/claude-dev-kit/compare/v1.6.0...v1.7.0
[1.4.1]: https://github.com/vvalotto/claude-dev-kit/compare/v1.4.0...v1.4.1
[1.4.0]: https://github.com/vvalotto/claude-dev-kit/compare/v1.3.0...v1.4.0
[1.3.0]: https://github.com/vvalotto/claude-dev-kit/compare/v1.1.0...v1.3.0
[1.1.0]: https://github.com/vvalotto/claude-dev-kit/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/vvalotto/claude-dev-kit/releases/tag/v1.0.0
