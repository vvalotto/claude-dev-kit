# Reporte de Validación — API REST de Contactos

**Fecha:** 2026-12-24 · **Perfil:** `flask-rest` · **Historia:** US-055

Todo lo que sigue se puede repetir con los comandos que se indican, desde la carpeta del proyecto. Las pruebas se corrieron con Python 3.10 y 3.13.

## Tests

```bash
pytest
```

| Suite | Tests |
|---|---|
| Unitarios (`tests/unit/`) | 35 |
| Integración (`tests/integration/`) | 50 |
| BDD (`tests/step_defs/`) | 10 |
| **Total** | **95** |

- **Unitarios:** las reglas de `Contact` y `ContactService` con un doble del repositorio.
- **Integración:** la API completa con el cliente de pruebas de Flask. Los dos repositorios pasan por los mismos tests, porque cumplen el mismo contrato.
- **BDD:** los escenarios de `tests/features/US-055-contacts.feature`, en español.

## Calidad

```bash
pytest --cov=app --cov-branch
pylint app
radon cc app/ -a
radon mi app/ -s
```

| Métrica | Resultado | Umbral |
|---|---|---|
| Pylint | 10.00 | ≥ 8.0 |
| Cobertura, con ramas | 100 % | ≥ 90 % |
| Complejidad ciclomática máxima | 5 | ≤ 10 |
| Índice de mantenibilidad mínimo | 55.6 | ≥ 20 |

Pylint no deja avisos.

## Controles de la guía

Los comandos de "Cómo verificar" de la [guía `flask-rest`](../../../skills/implement-us/guides/flask-rest.md) dan vacío, como se espera:

```bash
grep -rnE "^(from|import) (flask|app\.servicios|app\.datos)" app/general/contacts/
grep -rnE "^(from|import) (flask|app\.servicios)" app/datos/contacts/
grep -rnE "^(from|import) app\.datos\.contacts\.(memoria|persistidor|db)" app/servicios/contacts/
grep -n "^class .*Error" app/servicios/contacts/errors.py
```

## Prueba manual

Se levantó con `python main.py` y se crearon, leyeron y borraron contactos con `curl`, con los dos almacenamientos. Con el archivo JSON, los contactos siguen ahí después de reiniciar.

## Estado

**Aprobado.** El proyecto cumple los umbrales de calidad y la guía de su perfil.
