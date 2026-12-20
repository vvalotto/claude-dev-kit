# Guía de diseño: flask-rest

**Perfil:** `customizations/flask-rest.json` · **Patrón:** arquitectura en capas por feature (`servicios → general ← datos`), Flask sincrónico con Blueprints y application factory

> Reglas cortas y verificables. El perfil dice **qué archivos se crean** (`component_structure`) y las convenciones HTTP (`api_conventions`); esta guía dice **cómo se relacionan**. Si el `architecture_doc` del proyecto contradice una regla, manda el documento del proyecto.

## Dependencias permitidas

`general/` es el centro: no importa a ninguna otra capa. `servicios/` y `datos/` dependen de él.

| Capa | Puede importar | No puede importar |
|---|---|---|
| `general/` | su propio `general/` y la librería estándar | `flask`, `servicios/`, `datos/` |
| `servicios/` | `general/`, `flask` | implementaciones concretas de `datos/` |
| `datos/` | `general/` (modelos y la interfaz del repositorio) | `flask`, `servicios/` |
| `app/__init__.py` y `Configurador` | todas las capas | (es el único lugar que las une) |

## Reglas

1. **`general/` es agnóstico de framework.** Ni `flask`, ni `request`, ni `jsonify`. Contiene los modelos, el service opcional, la interfaz del repositorio y las excepciones del feature.
2. **La interfaz del repositorio (ABC) vive en `general/{feature}/repositorio.py`**: es un puerto del dominio. `datos/` la implementa; `general/` no conoce ninguna implementación.
3. **El endpoint es delgado.** Valida el request, llama al service o al repositorio inyectado y serializa con `jsonify`. Sin lógica de negocio.
4. **Los modelos de dominio son `dataclass`** con `to_dict()`, y la validación vive en el modelo.
5. **Todo repositorio es una ABC con al menos una implementación concreta** (`memoria`, `json` o `db`). El endpoint nunca instancia una implementación concreta.
6. **Las implementaciones se eligen en un solo lugar** (el `Configurador` o `create_app`) y se inyectan.
7. **Los mappers hacen la conversión** dict/JSON/fila ↔ modelo. No hay conversiones sueltas en los endpoints.
8. **Las excepciones del dominio** se definen en `general/{feature}/exceptions.py`. Solo `servicios/errors.py` las traduce a HTTP con `@errorhandler`.
9. **Todo blueprint se registra en `create_app`**, con prefijo `/api/...`.
10. **Códigos de estado, paginación y filtros según `api_conventions`.**

## Clases base

El perfil no exige clases base propias: `ABC` para repositorios y `dataclass` para modelos. Si el proyecto define alguna otra, usala e importala desde donde esté definida. No inventes rutas de importación.

## Anti-patrones

- Un `import flask` o `jsonify` dentro de `general/`.
- Un endpoint que instancia `ProductoRepositoryMemoria()` en vez de recibirlo.
- Que `general/` importe una implementación de `datos/`.
- Definir excepciones de dominio en `servicios/errors.py`.
- Un blueprint no registrado en `create_app`.
- Lógica de negocio dentro de un mapper o de un endpoint.

## Cómo verificar

Cada comando debe dar vacío (`{feature}` es el nombre del feature):

```bash
# Regla 1: general no importa flask ni otras capas
grep -rnE "^(from|import) (flask|app\.servicios|app\.datos)" app/general/{feature}/
# datos no importa flask ni servicios
grep -rnE "^(from|import) (flask|app\.servicios)" app/datos/{feature}/
# Regla 3 y 5: servicios no importa implementaciones concretas de datos
grep -rnE "^(from|import) app\.datos\.{feature}\.(memoria|persistidor|db)" app/servicios/{feature}/
# Regla 8: las excepciones de dominio no se definen en errors.py
grep -n "^class .*Error" app/servicios/{feature}/errors.py
```
