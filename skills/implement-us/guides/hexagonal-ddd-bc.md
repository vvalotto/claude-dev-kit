# Guía de diseño: hexagonal-ddd-bc

**Perfil:** `customizations/hexagonal-ddd-bc.json` · **Patrón:** Hexagonal + DDD organizado por Bounded Context (`domain → application → infrastructure → api`)

> Reglas cortas y verificables. El perfil dice **qué piezas y rutas** se crean (`component_structure`); esta guía dice **cómo se relacionan**. Si el `architecture_doc` del proyecto contradice una regla, manda el documento del proyecto. Los nombres del dominio (agregados, eventos, métodos) salen del glosario del proyecto, no se inventan.

## Dependencias permitidas

| Capa | Puede importar | No puede importar |
|---|---|---|
| `domain/` | su propio `domain/` y `shared/domain/` | `application/`, `infrastructure/`, `api/`, frameworks, ORM |
| `application/` | `domain/` | `infrastructure/`, `api/` |
| `infrastructure/` | `domain/` (implementa sus puertos), librerías de persistencia | `api/` |
| `api/` | `application/` | `domain/` directo, `infrastructure/` |
| `src/bootstrap.py` | todas las capas | (es el único lugar que las une) |

## Reglas

1. **El dominio es puro.** Sin I/O, sin framework, sin ORM, sin reloj ni azar directos.
2. **El aggregate es la unidad de consistencia y de transacción.** Un handler de comando modifica un solo aggregate.
3. **Los invariantes viven en el aggregate.** El estado cambia solo con métodos del lenguaje ubicuo; nunca con setters ni asignación desde afuera.
4. **Los aggregates se referencian por ID**, con un Value Object, no por objeto.
5. **Los Value Objects son inmutables**, validan al construirse y comparan por valor.
6. **Las Entities hijas** solo se alcanzan a través de su aggregate root.
7. **Los Domain Services** contienen lógica que no pertenece a un solo aggregate. No guardan estado ni conocen infraestructura.
8. **Los eventos de dominio** se nombran en pasado, son inmutables, los acumula el aggregate y los publica la capa de aplicación después de persistir.
9. **Un handler de comando = un caso de uso:** cargar, invocar al aggregate, persistir. Sin lógica de negocio.
10. **Los query handlers no tienen efectos** y devuelven DTOs definidos en `application/queries/`.
11. **Los puertos nacen de lo que el dominio necesita**, son abstractos (`ABC` o `Protocol`) y se implementan en `infrastructure/`.
12. **Entre BCs solo se habla por puertos**, con una ACL en la infraestructura del BC consumidor. Nunca imports directos entre BCs.
13. **El cableado vive solo en `src/bootstrap.py`:** ahí se elige qué repositorio concreto recibe cada handler. Ninguna otra capa instancia infraestructura.
14. **Event Sourcing o CRUD** lo define el `architecture_doc` para cada BC y queda anotado en el plan. Con Event Sourcing los eventos son la fuente de verdad; con CRUD, el aggregate guarda estado directo y los eventos son opcionales.

## Clases base

El perfil no exige clases base de framework. Si el proyecto define una (por ejemplo `AggregateRoot` o `ValueObject` en `shared/domain/`), usala e importala desde donde esté definida. Si no existe, usá Python plano (`@dataclass(frozen=True)` para Value Objects y eventos). No inventes rutas de importación.

## Anti-patrones

- Un modelo de ORM o un esquema de API usado como aggregate.
- Lógica de negocio en un handler, en un repositorio o en el router.
- `application/` instanciando un repositorio concreto.
- Un aggregate que carga o modifica a otro aggregate.
- Importar un BC desde otro BC.
- Eventos de dominio con nombre en presente o imperativo.

## Cómo verificar

Cada comando debe dar vacío (`{bc}` es el nombre del Bounded Context):

```bash
# Regla 1: el dominio no importa otras capas ni frameworks
grep -rnE "^(from|import) .*(application|infrastructure|api|sqlalchemy|fastapi|flask|requests)" src/{bc}/domain/
# application no importa infrastructure ni api
grep -rnE "^(from|import) .*(infrastructure|api)" src/{bc}/application/
# api no importa domain ni infrastructure
grep -rnE "^(from|import) .*(\.domain|infrastructure)" src/{bc}/api/
# Regla 12: ningún BC importa a otro BC (ajustar {otro_bc})
grep -rn "src\.{otro_bc}\|from {otro_bc}" src/{bc}/
```
