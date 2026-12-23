# Guía de Personalización

**Última Actualización:** 2026-12-23
**Audiencia:** Usuario avanzado

Cómo adaptar el kit a tu proyecto sin tocar lo que trae. La regla: los archivos bundleados (perfiles, guías, templates) son referencia y se actualizan con el kit; tu adaptación vive en archivos propios.

---

## 1. Elegir un perfil

| Perfil | Stack | Arquitectura |
|--------|-------|--------------|
| `pyqt-mvc` | PyQt6 desktop | MVC |
| `fastapi-rest` | FastAPI | En capas |
| `flask-rest` | Flask API | En capas |
| `flask-webapp` | Flask + Jinja2 + JS | BFF + SSR |
| `generic-python` | Python sin framework | Flexible |
| `hexagonal-ddd-bc` | Python DDD | Hexagonal por Bounded Context |
| `clean-architecture-bc` | FastAPI + SQLAlchemy async | Clean Architecture por Bounded Context |

Se elige al instalar (`installer.py --profile {nombre}`) y queda en `.claude/config.json`. Para listarlos con su descripción:

```bash
jq -r '"\(.profile_metadata.name): \(.profile_metadata.description)"' .claude/skills/implement-us/customizations/*.json
```

---

## 2. Adaptar a tu arquitectura real: `/adapt-project`

Si ningún perfil encaja, corré `/adapt-project` una vez. El skill:

1. Diagnostica tu proyecto (estructura, tests, convenciones) y te pregunta solo lo que no pudo inferir.
2. Copia el perfil más cercano a `customizations/{slug}-custom.json` y su guía a `guides/{slug}-custom.md`, y los adapta.
3. Apunta `.claude/config.json` al perfil nuevo y deja `docs/plans/PROJECT-CONTEXT.md`.
4. Valida con `python .claude/scripts/validate-setup.py --profile {slug}-custom` y te pide **aprobar**, **ajustar** o **rechazar**.

Si volvés a correrlo, la adaptación anterior se renombra a `.prev`; no se pisa.

---

## 3. Qué es de quién

| Querés cambiar | Dónde | Cómo |
|----------------|-------|------|
| Rutas y archivos por componente | Perfil custom (`component_structure`) | Editar el JSON y validar con `--profile` |
| Clases base, reglas de dependencias, anti-patrones | Guía custom (`guides/{slug}-custom.md`) | Editar la guía; las fases la leen en cada US |
| Estructura y marcadores de tests | Perfil custom (`test_framework_config`) | Editar el JSON |
| Umbrales de calidad | `pyproject.toml` | Ver [Configuración](configuration.md#umbrales-de-calidad-pyprojecttoml) |
| Si una HU lleva BDD, qué fases corren | Contexto de la US | Se decide en la Fase 0 (`bdd` y `phases`) |
| Texto o estructura de un template | `templates/` | Editar el template; ver [templates](../../templates/README.md) |
| Arquitectura de referencia del proyecto | Documento de arquitectura | Manda sobre el perfil; lo detecta la Fase 0 |

No hay opciones para saltar fases sueltas ni para relajar umbrales: lo primero se decide por US en la Fase 0 y lo segundo con una excepción explícita (`[aceptar excepción {métrica}: {motivo}]`).

---

## 4. Snippets y templates

Los **snippets** son bloques por perfil (clave `snippets` del perfil) que los templates de test y el plan usan como líneas opcionales: `integration_checklist`, `test_imports` y `test_fixtures`. Para agregar uno: definilo en tu perfil custom y usalo en el template como `{SNIPPET:id}`. Detalle y variables de cada template: [templates/README.md](../../templates/README.md).

---

## 5. Problemas frecuentes

| Síntoma | Causa y solución |
|---------|------------------|
| La Fase 0 dice que el perfil no existe | `profile` de `.claude/config.json` no coincide con un archivo de `customizations/`. Usá el nombre exacto, sin `.json` |
| `--profile` marca "idéntico a {perfil}" | El perfil custom es una copia sin adaptar: ajustá rutas, tests y guía |
| `--profile` marca `design_guide no existe` | Falta `guides/{slug}-custom.md` o la ruta del perfil es incorrecta |
| Las fases usan rutas que no son las de tu proyecto | El perfil no refleja tu estructura: corré `/adapt-project` con **[actualizar]** |
