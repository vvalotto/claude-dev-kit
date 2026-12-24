# ADR-001: Funciones puras con los archivos en los bordes

**Estado:** aceptado (2026-02-17), revisado el 2026-12-24  
**Historia:** US-057

## Contexto

La herramienta tiene cuatro comandos (`convert`, `filter`, `merge` y `stats`) y ningún framework que imponga una estructura. La primera versión tenía un módulo por comando, y cada uno validaba, abría, leía y calculaba. Para probar un filtro había que crear un archivo, y las validaciones se repetían.

## Opciones

| Opción | A favor | En contra |
|---|---|---|
| Un solo archivo | Mínima | No se puede probar por partes |
| Un módulo por comando (la versión anterior) | Fácil de ubicar | Mezcla archivos y reglas en cada módulo |
| Click | Cómodo para muchas opciones | Dependencia externa para cuatro comandos |
| **Paquete con API pública, funciones puras y archivos en los bordes** | Las reglas se prueban sin disco, y sirve como biblioteca | La línea de comandos tiene que unir las piezas |

## Decisión

```
cli.py  →  API pública (__init__.py)
             ├── csv_files.py                          lee y escribe
             └── filtering.py, merging.py, stats.py    calculan
                   └── csv_data.py                     el dato que circula
```

- El paquete vive en `src/csvtool/` y se instala con `pyproject.toml`.
- `__init__.py` declara en `__all__` lo que se puede usar. `cli.py` no importa nada más.
- Los errores heredan de `CsvToolError`. La línea de comandos captura ese y ningún otro.

## Consecuencias

- Un comando nuevo es una función pura y unas líneas en `cli.py`.
- El paquete se puede usar desde otro programa.
- Los archivos se cargan completos en memoria. Para archivos enormes habría que procesarlos fila por fila.
