# Fase 0: Validación de Contexto

**Qué aprobás:** Ninguna. Vos decidís perfil, BDD y umbrales dentro de la fase; un STOP detiene lo que falte.

## Qué hace

- Elige el perfil activo (`profile` de `.claude/config.json`) y lee `PROJECT-CONTEXT.md` si existe.
- Verifica las herramientas con `validate-setup.py --tools`. Si falta alguna, se detiene y te lista el `pip install`.
- Prepara el proyecto para los quality gates: propone **CodeGuard** como primera opción y, si no, `pylint` y `radon`; escribe los umbrales en `pyproject.toml` (con tu confirmación), sugiere los `disable` de pylint del perfil y registra los marcadores de pytest del perfil.
- Obtiene la Historia de Usuario, la congela y propone si lleva **BDD**. Respondés `[confirmar]`, `[sin-bdd]`, `[con-bdd]` o `[ajustar]`.
- Inicia el tracking, valida el documento de arquitectura y genera el contexto, que verifica con `--context`.
- Si ya había un contexto de una sesión interrumpida, pregunta si lo retoma o lo rehace.

## Qué produce

- `docs/plans/{US_ID}-context.md` (perfil, `bdd`, `phases`, arquitectura, CodeGuard)
- `docs/plans/{US_ID}-us.md` si la HU es externa
- `.claude/tracking/{US_ID}-tracking.json`
- Umbrales en `pyproject.toml`

## Si falla

Una herramienta faltante, una HU sin criterios de aceptación o un perfil inexistente detienen la fase hasta que se resuelvan.

---

> **Fuente de verdad:** [`skills/implement-us/phases/phase-0-validation.md`](../../../skills/implement-us/phases/phase-0-validation.md). Esta página es un resumen para el usuario; el detalle de cada paso está ahí. Las rutas de los artefactos están en [`artifacts.md`](../../../skills/implement-us/artifacts.md).

[Índice del skill](index.md) · [Fase 1 →](phase-1.md)
