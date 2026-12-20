# Guía de diseño: clean-architecture-bc

**Perfil:** `customizations/clean-architecture-bc.json` · **Patrón:** Clean Architecture organizada por Bounded Context (`entities → use_cases → interface_adapters → frameworks`)

> Reglas cortas y verificables. El perfil dice **qué piezas y rutas** se crean (`component_structure`); esta guía dice **cómo se relacionan**. Si el `architecture_doc` del proyecto contradice una regla, manda el documento del proyecto. El stack por defecto del perfil es FastAPI + SQLAlchemy async; las reglas de capas valen para cualquier stack, y solo el router y los modelos ORM dependen de él.

## Dependency Rule

Las dependencias del código fuente apuntan solo hacia adentro. Nada de un círculo interno conoce algo de un círculo externo.

| Capa | Puede importar | No puede importar |
|---|---|---|
| `entities/` | su propio `entities/` | `use_cases/`, `interface_adapters/`, `frameworks/`, cualquier framework |
| `use_cases/` | `entities/` | `interface_adapters/`, `frameworks/` |
| `interface_adapters/` | `use_cases/` (puertos y DTOs) | `entities/` directo, `frameworks/` |
| `frameworks/` | todas las capas internas (implementa puertos y conecta) | — |
| `src/bootstrap.py` | todas las capas | (es el único lugar que las une) |

## Reglas

1. **Las entities contienen las reglas de negocio de la empresa**, sin I/O, framework ni ORM. Los value objects también viven en `entities/`.
2. **Las excepciones de dominio se definen en `entities/exceptions.py`.** Los use cases las lanzan; solo el router las traduce a HTTP.
3. **Un use case = una regla de negocio de la aplicación:** recibe un `{Nombre}Input`, orquesta entities a través de puertos y devuelve un `{Nombre}Output`.
4. **Los DTOs `{Nombre}Input` y `{Nombre}Output` viven en el archivo de su use case.** Son estructuras simples e inmutables.
5. **Lo que cruza un límite es un DTO**, nunca una entity ni un modelo del framework.
6. **Los puertos nacen de lo que necesita el use case**, son abstractos (`ABC` o `Protocol`) y viven en `use_cases/ports/`.
7. **El use case no conoce HTTP, SQL ni mensajería.** Solo habla con puertos.
8. **El Controller es delgado:** traduce el request externo a `Input`, invoca el use case y traduce el `Output` a la respuesta. Sin lógica de negocio.
9. **Dónde va cada implementación de un puerto:** lo que se ata a un framework de persistencia (repositorios, modelos ORM) va en `frameworks/`; lo que adapta un servicio externo (pagos, notificaciones, APIs de terceros) va en `interface_adapters/gateways/`.
10. **Los modelos ORM viven en `frameworks/models/`** y nunca salen de `frameworks/`: el repositorio los traduce a entities.
11. **El router solo expone endpoints,** delega en el Controller y traduce excepciones de dominio a códigos de estado.
12. **Entre BCs solo se habla por puertos**, con una ACL en `interface_adapters/gateways/` del BC consumidor. Nunca imports directos entre BCs.
13. **El cableado vive solo en `src/bootstrap.py`:** ahí se elige qué repositorio y qué gateway concretos recibe cada use case.

## Clases base

El perfil no exige clases base de framework. Si el proyecto define alguna (por ejemplo una `Entity` base en `entities/`), usala e importala desde donde esté definida. Si no existe, usá Python plano. No inventes rutas de importación.

## Anti-patrones

- Un modelo ORM o un esquema de la API usado como entity.
- Un use case que importa `fastapi`, `sqlalchemy` o un repositorio concreto.
- Un Controller que importa una entity o un repositorio.
- Lógica de negocio en el router, en el Controller o en el repositorio.
- Un DTO de entrada que expone campos del request HTTP tal cual.
- Imports directos entre BCs.

## Cómo verificar

Cada comando debe dar vacío (`{bc}` es el nombre del Bounded Context):

```bash
# Dependency Rule: entities no importa capas externas ni frameworks
grep -rnE "^(from|import) .*(use_cases|interface_adapters|frameworks|fastapi|sqlalchemy|pydantic)" src/{bc}/entities/
# use_cases no importa interface_adapters, frameworks ni frameworks web/ORM
grep -rnE "^(from|import) .*(interface_adapters|frameworks|fastapi|sqlalchemy)" src/{bc}/use_cases/
# Controller no importa entities ni frameworks
grep -rnE "^(from|import) .*(\.entities|frameworks)" src/{bc}/interface_adapters/controllers/
# Regla 12: ningún BC importa a otro BC (ajustar {otro_bc})
grep -rn "src\.{otro_bc}\|from {otro_bc}" src/{bc}/
```
