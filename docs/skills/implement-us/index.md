# Skill: implement-us

Implementa una Historia de Usuario (US) de punta a punta en 10 fases: contexto, BDD, plan, código, tests, calidad, documentación y reporte. Cada fase termina con una aprobación tuya (salvo la Fase 0), y todo lo que se puede comprobar con un comando se comprueba con un comando.

> **Fuente de verdad:** [`skills/implement-us/skill.md`](../../../skills/implement-us/skill.md) (orquestador), [`conventions.md`](../../../skills/implement-us/conventions.md) y [`artifacts.md`](../../../skills/implement-us/artifacts.md). Esta documentación es el resumen para el usuario.

---

## Uso

```bash
/implement-us US-001
/implement-us US-001 --producto mi_producto
```

Si la HU no lleva BDD no se indica al invocar: se decide en la Fase 0 y queda en el contexto.

## Antes de empezar

- Framework instalado en `.claude/` (ver [Getting Started](../../user/getting-started.md)) y un perfil activo en `.claude/config.json`.
- Si ningún perfil describe tu arquitectura, corré `/adapt-project` una vez: genera un perfil y una guía de diseño calibrados.
- La Fase 0 verifica las herramientas (`pytest`, `pytest-cov`, `pylint`, `radon`, plugins del perfil, y `codeguard` si está) y se detiene si falta alguna.

## Cómo se aprueba

Respondés con **tres palabras** y solo con ellas:

| Respuesta | Efecto |
|-----------|--------|
| `aprobar` | La fase avanza |
| `ajustar {indicación}` | El agente aplica lo indicado, revalida y vuelve a presentar |
| `rechazar` | El agente pregunta el motivo y vuelve al paso o fase que corresponda |

Cualquier otra respuesta (un "ok", una duda) no cuenta como aprobación. Hay **una aprobación por fase**, al final; la Fase 3 aprueba por componente y la Fase 0 no tiene.

## Las 10 fases

| Fase | Qué hace | Qué aprobás |
|------|----------|-------------|
| [0](phase-0.md) | Contexto, herramientas, quality gates, HU y decisión de BDD | — |
| [1](phase-1.md) | Escenarios Gherkin | Escenarios |
| [2](phase-2.md) | Plan de implementación con contratos | Plan |
| [3](phase-3.md) | Código tarea por tarea, tests de caja negra primero | Cada componente |
| [4](phase-4.md) | Tests unitarios de caja blanca y cobertura de ramas | Tests |
| [5](phase-5.md) | Tests de integración por dependencia | Tests |
| [6](phase-6.md) | Steps BDD ejecutados y verificaciones manuales | Resultado |
| [7](phase-7.md) | Calidad de los archivos del plan | Resultado |
| [8](phase-8.md) | Docstrings, arquitectura, CHANGELOG, README | Documentación |
| [9](phase-9.md) | Reporte final y cierre del tracking | Reporte |

Sin BDD se omiten las fases 1 y 6. Diagramas: [diagrams.md](diagrams.md).

## Qué guía a qué

El **plan** define *qué* se implementa; el **perfil** (`customizations/{perfil}.json`) y su **guía** (`guides/{perfil}.md`) definen *cómo*. Los umbrales de calidad viven en el `pyproject.toml` del proyecto: el perfil solo los sugiere. Ante una discrepancia manda el documento de arquitectura del proyecto, después el perfil y después lo que ya hace el código.

## Perfiles

`pyqt-mvc`, `fastapi-rest`, `flask-rest`, `flask-webapp`, `generic-python`, `hexagonal-ddd-bc` y `clean-architecture-bc`. El detalle de cada uno está en su guía (`skills/implement-us/guides/`). Para listarlos con su descripción:

```bash
jq -r '"\(.profile_metadata.name): \(.profile_metadata.description)"' .claude/skills/implement-us/customizations/*.json
```

## Retomar y volver atrás

- **Retomar:** el tracking es la autoridad. Una fase completada en el tracking es una fase aprobada. El orquestador retoma la fase en curso o la primera de `phases` sin completar.
- **Volver a una fase anterior:** si una fase falla por algo cuyo origen está antes (un plan incompleto), se repite esa fase y todas las siguientes hasta la que falló. Aprobás de nuevo solo lo que cambió. Tras 2 intentos fallidos, el agente se detiene y te informa.

## Tracking de tiempo

Registra el tiempo **real** por fase y por tarea (el skill no maneja estimaciones). Comandos de usuario: `/track-pause`, `/track-resume`, `/track-status`, `/track-report`, `/track-history`. Arquitectura: [tracking](../../developer/architecture/tracking.md).

## Artefactos

Mapa completo con productor, consumidor y comando de verificación: [`artifacts.md`](../../../skills/implement-us/artifacts.md).
