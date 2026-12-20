# Guía de diseño: generic-python

**Perfil:** `customizations/generic-python.json` · **Patrón:** ninguno forzado (módulos y paquetes Python sin framework)

> Este perfil no impone capas: fija reglas mínimas de calidad y de dependencias. Si el proyecto tiene un `architecture_doc`, manda ese documento. Si el proyecto ya sigue una arquitectura concreta (hexagonal, MVC, etc.), conviene usar el perfil que le corresponde en vez de este.

## Dependencias permitidas

| Elemento | Puede importar | No puede importar |
|---|---|---|
| Módulo de la biblioteca (`src/{pkg}/`) | librería estándar, librerías de terceros declaradas, otros módulos del mismo paquete | `cli.py`, scripts, tests |
| `cli.py` / `__main__.py` | la API pública del paquete (`__init__`) | detalles internos del paquete |
| Tests | el paquete, `pytest`, mocks | nada que el paquete use solo para ejecutarse |

Los módulos de bajo nivel no importan a los de alto nivel, y no hay ciclos de imports.

## Reglas

1. **Una clase o módulo, una responsabilidad.** Si para describirlo hace falta una "y", se divide.
2. **La API pública se declara en `__init__.py` con `__all__`.** Lo que no está ahí es interno.
3. **Type hints en todos los parámetros y retornos públicos.** Para duck typing se usa `typing.Protocol`.
4. **Docstrings en módulos, clases y funciones públicas** (estilo Google o NumPy). No se desactivan los chequeos de docstrings de pylint.
5. **Funciones puras donde sea posible.** El I/O (archivos, red, base de datos, reloj) queda en los bordes y se inyecta, no se llama desde la lógica.
6. **Las dependencias externas se reciben por parámetro o por constructor,** no se crean dentro de la clase. Se prefiere composición sobre herencia profunda.
7. **Excepciones propias en `exceptions.py`,** heredando de `Exception`. Nunca `except:` desnudo ni `except Exception: pass`.
8. **`logging`, no `print()`,** en el código de la biblioteca. `print` solo en `cli.py`, para la salida del usuario.
9. **Sin estado global mutable.** Las constantes van en `constants.py`.
10. **El punto de entrada (`cli.py`) es delgado:** parsea argumentos y delega en la API pública.

## Anti-patrones

- `from modulo import *`.
- Un módulo `utils.py` que acumula funciones sin relación.
- Lógica de negocio dentro de `cli.py` o de un script.
- Una clase que abre archivos o conexiones en su `__init__`.
- Un `except` que traga el error sin registrarlo.
- Importar un módulo solo por su efecto secundario.

## Cómo verificar

Cada comando debe dar vacío (`{pkg}` es el paquete):

```bash
# Regla 8: sin print() en la biblioteca (cli.py queda fuera)
grep -rn "print(" src/{pkg}/ --include=*.py | grep -v "cli.py"
# Anti-patrón: imports con asterisco
grep -rn "import \*" src/{pkg}/
# Regla 7: excepciones silenciadas
grep -rnE "except( Exception)?:\s*(pass)?$" src/{pkg}/
# Regla 2: cada paquete declara su API pública
grep -L "__all__" src/{pkg}/__init__.py
```
