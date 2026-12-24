# Reporte de Validación — Aplicación de Blog

**Fecha:** 2026-12-24 · **Perfil:** `flask-webapp` · **Historia:** US-056

Todo lo que sigue se puede repetir con los comandos que se indican, desde la carpeta del proyecto. Las pruebas se corrieron con Python 3.10 y 3.13.

## Tests

```bash
pytest
```

| Suite | Tests |
|---|---|
| Unitarios (`tests/unit/`) | 29 |
| Integración (`tests/integration/`) | 30 |
| BDD (`tests/step_defs/`) | 10 |
| **Total** | **69** |

- **Unitarios:** formularios, helpers, configuración y `APIClient` con un doble de `requests`.
- **Integración:** las rutas con un doble de `APIClient`, y `APIClient` contra el backend de demostración, levantado en un puerto libre.
- **BDD:** los escenarios de `tests/features/US-056-blog.feature`, con la aplicación completa y el backend real.

Tres tests cuidan la seguridad: el contenido de un post se escapa, eliminar sin token CSRF no borra nada, y en producción no se arranca sin `SECRET_KEY`.

## Calidad

```bash
pytest --cov=webapp --cov-branch
pylint webapp
radon cc webapp/ -a
radon mi webapp/ -s
```

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 9.70 | ≥ 8.0 |
| Cobertura, con ramas | 100 % | ≥ 90 % |
| Complejidad ciclomática máxima | 4 | ≤ 10 |
| Índice de mantenibilidad mínimo | 48.9 | ≥ 20 |

Pylint deja un aviso que no se corrige: `too-few-public-methods` en los formularios y en las clases de configuración, que solo declaran datos.

## Controles de la guía

Los comandos de "Cómo verificar" de la [guía `flask-webapp`](../../../skills/implement-us/guides/flask-webapp.md) dan vacío, como se espera:

```bash
grep -rn "import requests\|requests\." webapp/ --include=*.py | grep -v "webapp/api_client.py"
grep -rn "|safe" webapp/templates/
grep -rnE "https?://" webapp/ --include=*.py | grep -v "webapp/config.py"
grep -rnE "(src|href)=\"/?static/" webapp/templates/
```

## Prueba manual

Se levantaron los dos procesos, se creó un post de dos líneas y se abrieron en un navegador las páginas de detalle y de confirmación.

## Estado

**Aprobado.** El proyecto cumple los umbrales de calidad y la guía de su perfil.
