# Skill: implement-us

**Comando:** `/implement-us`

Implementa una Historia de Usuario (US) de punta a punta: contexto, BDD, plan, código, tests, calidad, documentación y reporte. Este archivo es el **orquestador**: decide qué fase corre y cuándo. El trabajo de cada fase está en `phases/phase-N-*.md`.

> Si ningún perfil de `customizations/` describe la arquitectura real del proyecto, corré `/adapt-project` una vez antes de la primera US: genera un perfil calibrado.

---

## Uso

```bash
/implement-us US-001
/implement-us US-001 --producto {PRODUCT}
```

- `US-XXX`: identificador de la Historia de Usuario (obligatorio).
- `--producto`: nombre del producto o módulo (opcional, default `main`).

Si la HU no lleva BDD, no se indica acá: lo decide el usuario en la Fase 0 y queda en `bdd: false` y en `phases` del contexto.

---

## Qué guía a qué

| Fuente | Define |
|--------|--------|
| **Plan** (`docs/plans/{US_ID}-plan.md`) | *Qué* se implementa: tareas, archivos, contrato |
| **Perfil** (`customizations/{perfil}.json`) y su guía (`guides/`) | *Cómo*: estructura, convenciones, herramientas |
| **Contexto** (`docs/plans/{US_ID}-context.md`) | Perfil activo, `bdd`, `phases`, arquitectura, CodeGuard |
| **`pyproject.toml` del proyecto** | Umbrales de calidad (el perfil solo los sugiere) |

Precedencia ante discrepancias: documento de arquitectura del proyecto > perfil > lo que ya hace el código. Las rutas de todos los artefactos están en [`artifacts.md`](./artifacts.md).

Valores que viajan entre fases: `{US_ID}`, `{US_TITLE}`, `{STORY_POINTS}`, `{PRODUCT}` (los fija la Fase 0) y `{ARCHITECTURE_PATTERN}` y `{PROFILE}` (salen del contexto). El resto lo resuelve el perfil.

---

## Fases

| Fase | Archivo | Qué produce | Aprobación |
|------|---------|-------------|------------|
| 0 | [`phase-0-validation.md`](./phases/phase-0-validation.md) | Contexto de la US y tracking iniciado | — |
| 1 | [`phase-1-bdd.md`](./phases/phase-1-bdd.md) | Escenarios `.feature` y diseño de pruebas | Escenarios |
| 2 | [`phase-2-planning.md`](./phases/phase-2-planning.md) | Plan de implementación | Plan |
| 3 | [`phase-3-implementation.md`](./phases/phase-3-implementation.md) | Código, tarea por tarea, con tests de caja negra primero | Cada componente |
| 4 | [`phase-4-unit-tests.md`](./phases/phase-4-unit-tests.md) | Tests unitarios de caja blanca y cobertura de ramas | Tests |
| 5 | [`phase-5-integration-tests.md`](./phases/phase-5-integration-tests.md) | Tests de integración por dependencia | Tests |
| 6 | [`phase-6-bdd-validation.md`](./phases/phase-6-bdd-validation.md) | Steps BDD ejecutados y verificaciones manuales | Resultado |
| 7 | [`phase-7-quality-gates.md`](./phases/phase-7-quality-gates.md) | `quality.json` (solo archivos del plan) | Resultado |
| 8 | [`phase-8-documentation.md`](./phases/phase-8-documentation.md) | Docs y CHANGELOG actualizados | Documentación |
| 9 | [`phase-9-final-report.md`](./phases/phase-9-final-report.md) | Reporte final y cierre del tracking | Reporte |

La convención común de los archivos de fase (estructura, aprobación, fallas, cierre) está en [`conventions.md`](./conventions.md). El usuario responde con **aprobar**, **ajustar** o **rechazar**; ninguna otra respuesta avanza.

---

## Cómo ejecuta el orquestador

1. **Empezar siempre por la Fase 0.** Si ya existe un contexto para la US, la Fase 0 pregunta si se retoma o se rehace.
2. Leer `phases` de `docs/plans/{US_ID}-context.md`: es la lista **final** de fases a correr (sin BDD faltan la 1 y la 6).
3. Ejecutar la fase siguiente de esa lista, leyendo su archivo completo y siguiéndolo en orden.
4. Cada fase termina con su aprobación, cierra su tracking, informa una línea y **devuelve el control** acá. Ninguna fase decide la siguiente.
5. Tras la última fase de la lista (la 9), la US está terminada.

Una fase con checklist de salida incompleto no cierra. El orquestador no salta fases de la lista ni da por hecho lo que no se verificó.

---

## Retomar una US interrumpida

El **tracking es la autoridad**: `end-phase` solo corre después de la aprobación del usuario, así que una fase completada en el tracking es una fase aprobada.

```bash
python .claude/tracking/tracker_cli.py status
```

- Si hay una **fase en curso**, se retoma esa. `start-phase` sobre una fase abierta la continúa, no la duplica; la fase vuelve a correr desde su Paso 1 y respeta los artefactos ya generados.
- Si no, la próxima es la primera de `phases` que no figura en **Fases completadas**.
- Sin tracking activo, o si no coincide con los artefactos, proponé una fase según los artefactos existentes (`artifacts.md`) y pedí confirmación. Si el tracking de la US ya está cerrado, informalo: la US está terminada.

---

## Volver a una fase anterior

Si una fase falla por algo cuyo origen está en otra anterior (un plan incompleto, un feature mal diseñado):

1. Informá al usuario la causa y a qué fase se vuelve.
2. Repetí esa fase y **todas las siguientes hasta la que falló**. Cada una vuelve a correr sus validaciones.
3. El usuario aprueba de nuevo **solo lo que cambió** (un feature o un plan nuevo). Lo que no cambió se confirma con una línea.
4. `start-phase` sobre una fase ya cerrada abre una entrada nueva: el tiempo de la repetición queda registrado aparte.

Si tras **2 intentos** la fase sigue fallando, informá al usuario y no sigas por tu cuenta. El detalle de cada fase está en su sección "Si esta fase falla".

---

## Tracking de tiempo

Registra tiempo **real** por fase y por tarea (el skill no maneja estimaciones). Las fases invocan estos comandos en sus pasos 🔴:

| Comando | Cuándo |
|---------|--------|
| `tracker_cli.py init {US_ID} "{US_TITLE}" {STORY_POINTS} {PRODUCT}` | Solo en la Fase 0, antes de `start-phase 0` |
| `tracker_cli.py start-phase N "Nombre"` | Al empezar cada fase |
| `tracker_cli.py end-phase N` | Al cerrar cada fase, después de la aprobación |
| `tracker_cli.py start-task {ID} "Nombre" {TIPO}` | Al iniciar cada tarea de la Fase 3 |
| `tracker_cli.py end-task {ID} [archivo]` | Al terminar cada tarea de la Fase 3 |
| `tracker_cli.py status` | Estado: fase en curso y fases completadas |
| `tracker_cli.py end` | Solo en la Fase 9, después de `end-phase 9` |

Todos se invocan como `python .claude/tracking/tracker_cli.py <comando>`. `end-phase` cierra una fase; `end` cierra el tracking completo de la US. Para pausar, retomar o ver reportes: `/track-pause`, `/track-resume`, `/track-status`, `/track-report`, `/track-history`.

---

## Documentos del skill

- [`artifacts.md`](./artifacts.md): rutas canónicas y artefactos de cada fase.
- [`conventions.md`](./conventions.md): convención de los archivos de fase.
- `config.json` y `customizations/*.json`: configuración base y perfiles.
- `guides/{perfil}.md`: guía de diseño de cada perfil.

---

**Versión:** 2.0.0
