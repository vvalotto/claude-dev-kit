# ADR-001: Flask con el dominio separado del almacenamiento

**Estado:** aceptado (2026-02-16), revisado el 2026-12-24  
**Historia:** US-055

## Contexto

La API de contactos es chica, pero es el ejemplo de un perfil: tiene que mostrar una estructura que siga sirviendo cuando el proyecto crezca. La primera versión usaba Blueprints y capas (`routes/`, `services/`, `models/`), con un diccionario global como base. El servicio leía ese diccionario directamente, así que cambiar el almacenamiento obligaba a cambiar el servicio.

## Opciones

| Opción | A favor | En contra |
|---|---|---|
| Todo en `app.py` | Mínima | Mezcla HTTP, reglas y datos |
| Flask-RESTX | Validación y Swagger incluidos | Otra dependencia, y ata el dominio a la librería |
| Blueprints con capas técnicas (la versión anterior) | Conocida y simple | El servicio depende del almacenamiento |
| **Dominio con interfaz de repositorio** | El dominio no depende de nada y se prueba solo | Más archivos |

## Decisión

Tres carpetas, con las dependencias hacia el dominio:

```
servicios/ (HTTP)  →  general/ (dominio)  ←  datos/ (almacenamiento)
```

- `general/contacts/` define `Contact`, `ContactService` y la interfaz `ContactRepository`.
- `datos/contacts/` la implementa en memoria y en un archivo JSON.
- `servicios/contacts/` expone las rutas en un Blueprint que recibe el servicio.
- `create_app()` elige la implementación según la configuración y une todo.

## Consecuencias

- Se cambia el almacenamiento por configuración, sin tocar rutas ni reglas.
- El servicio se prueba con un doble, sin levantar Flask.
- Cada aplicación tiene sus datos: los tests no se pisan entre sí.
- Hay más archivos que en una API de este tamaño escrita sin capas. Es el costo de que la estructura aguante.
