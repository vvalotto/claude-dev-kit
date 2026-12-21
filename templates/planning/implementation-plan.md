# Plan de Implementación: {US_ID} - {US_TITLE}

<!-- Template del plan de implementación (ver phases/phase-2-planning.md).
  Reglas:
  - Una tarea = un componente, con UN checkbox: `- [ ] T{n} — Nombre (tipo)`.
  - Los archivos van como subitems SIN checkbox; la Fase 3 marca solo el de la tarea.
  - Cada tarea declara `Contrato:` (firmas públicas como subitems, con tipos, retorno y excepciones)
    o `Contrato: ninguno — {motivo}` si no tiene API propia. Los tests de caja negra de la Fase 3 salen de ahí.
  - Cada tarea declara `Cubre: ACn, ...`; todos los criterios de la HU deben estar cubiertos.
  - Sin estimaciones de tiempo. Sin tests ni quality gates (Fases 4-7).
  Variables: {US_ID}, {US_TITLE}, {US_PRIORITY}, {US_POINTS}, {PROFILE}, {ARCHITECTURE_PATTERN},
  {USER_ROLE}, {USER_WANT}, {USER_BENEFIT}.
  Eliminá este comentario al generar el plan. -->

## Información de la Historia

**US:** {US_ID}
**Título:** {US_TITLE}
**Prioridad:** {US_PRIORITY}
**Puntos:** {US_POINTS}
**Perfil:** {PROFILE}
**Patrón:** {ARCHITECTURE_PATTERN}

## Resumen

**Como** {USER_ROLE}
**Quiero** {USER_WANT}
**Para** {USER_BENEFIT}

## Trazabilidad

| Criterio | Descripción | Tareas |
|---|---|---|
| AC1 | {descripción del criterio} | T1, T2 |
| AC2 | {descripción del criterio} | T2 |

## Tareas

- [ ] T1 — {Nombre del componente} ({tipo})
  - `{ruta/archivo.py}`: {responsabilidad principal}
  - Contrato:
    - `{Clase.metodo(param: tipo) -> retorno}` — {excepciones / precondiciones}
  - Cubre: AC1
- [ ] T2 — {Nombre del componente} ({tipo})
  - `{ruta/archivo.py}`: {responsabilidad principal}
  - Contrato:
    - `{Clase.metodo(param: tipo) -> retorno}`
  - Cubre: AC1, AC2
- [ ] T3 — Integración
  - {punto de conexión con un elemento existente}
  - Contrato: ninguno — {motivo, por ejemplo: solo cableado}
  - Cubre: AC1

## Dependencias e integración

| Elemento | ¿Existe? | Acción |
|---|---|---|
| {nombre} (`{ruta}`) | sí / no | reutilizar / modificar / crear |

**Historias bloqueantes:** ninguna
**Librerías nuevas:** ninguna
