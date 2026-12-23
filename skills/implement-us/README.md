# Skill: implement-us — documentación técnica

Estructura interna del skill. Para el usuario final: [docs/skills/implement-us/index.md](../../docs/skills/implement-us/index.md).

`implement-us` guía la implementación de una Historia de Usuario en proyectos Python a través de 10 fases (0 a 9). El **plan** define *qué* se implementa; el **perfil** y su **guía de diseño** definen *cómo*; los umbrales de calidad viven en el `pyproject.toml` del proyecto.

---

## Uso

```bash
/implement-us US-001
/implement-us US-001 --producto mi_producto
```

Si la HU no lleva BDD, se decide en la Fase 0 (`bdd: false` en el contexto); no hay parámetro para saltarlo.

---

## Estructura

```
skills/implement-us/
├── skill.md                   # Orquestador: fases, retomar, volver atrás, tracking
├── artifacts.md               # Rutas canónicas y artefactos de cada fase
├── conventions.md             # Convención de los archivos de fase (aprobación, fallas, cierre)
├── config.json                # Configuración base genérica
├── phases/                    # Una por fase: phase-0-validation.md … phase-9-final-report.md
├── customizations/            # Perfiles: estructura de componentes, tests, umbrales sugeridos
├── guides/                    # Guía de diseño de cada perfil (el "cómo")
└── README.md                  # Este archivo
```

Fuera del skill, lo que usa: `scripts/validate-setup.py` (verificación mecánica de cada fase), `templates/` (BDD, plan, tests, reporte) y `tracking/tracker_cli.py` (tiempo real por fase y tarea).

---

## Perfiles

| Perfil | Stack | Arquitectura | Cobertura sugerida |
|--------|-------|--------------|--------------------|
| `pyqt-mvc` | PyQt6 desktop | MVC | 90% |
| `fastapi-rest` | FastAPI | En capas | 95% |
| `flask-rest` | Flask API (sync) | En capas | 95% |
| `flask-webapp` | Flask + Jinja2 + JS | BFF + SSR | 90% (solo backend) |
| `generic-python` | Python sin framework | Flexible | 95% |
| `hexagonal-ddd-bc` | Python DDD | Hexagonal por Bounded Context | 90% |
| `clean-architecture-bc` | FastAPI + SQLAlchemy async | Clean Architecture por Bounded Context | 90% |

Los valores de calidad de un perfil son **sugeridos**: la Fase 0 los propone y los escribe en `pyproject.toml` con confirmación del usuario. Cada perfil apunta a su guía con `design_guide`.

Si ningún perfil describe la arquitectura real, `/adapt-project` genera un perfil custom y su guía, y `validate-setup.py --profile {nombre}` los valida.

---

## Instalación

El instalador copia el skill en `.claude/skills/implement-us/` y escribe `.claude/config.json` con la clave `profile`:

```bash
python installer.py                              # interactivo
python installer.py --profile pyqt-mvc --yes     # no interactivo
```

---

## Verificación

```bash
python -m pytest tests/ -q                        # suite del framework
python scripts/validate-setup.py --profile {perfil}   # un perfil y su guía
```

---

**Última actualización:** 2026-12-23 — refactor v2.0.0 (fases, orquestador, perfiles y guías alineados)
