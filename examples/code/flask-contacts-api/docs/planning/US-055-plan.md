# Plan de Implementación: US-055 - API REST de Contactos

> Reescrito el 2026-12-24, cuando el ejemplo se alineó con la guía de su perfil. Usa el formato vigente de `/implement-us`.

## Información de la Historia

**US:** US-055  
**Título:** API REST de Contactos  
**Prioridad:** Media  
**Puntos:** 3  
**Perfil:** flask-rest  
**Patrón:** Capas por carpeta: servicios → general ← datos

## Resumen

**Como** desarrollador frontend  
**Quiero** una API REST para gestionar contactos  
**Para** construir una aplicación de agenda de contactos

## Trazabilidad

| Criterio | Descripción | Tareas |
|---|---|---|
| AC1 | `GET /api/contacts` lista los contactos | T2, T3, T4, T5 |
| AC2 | `GET /api/contacts/{id}` devuelve un contacto, o 404 | T2, T3, T4, T5 |
| AC3 | `POST /api/contacts` crea un contacto y devuelve su ID | T1, T2, T3, T4, T5 |
| AC4 | `PUT /api/contacts/{id}` reemplaza un contacto y `PATCH` cambia solo lo enviado, o 404 | T1, T2, T3, T4, T5 |
| AC5 | `DELETE /api/contacts/{id}` elimina un contacto, o 404 | T2, T3, T4, T5 |
| AC6 | Un email con formato inválido se rechaza con 400 | T1, T5 |
| AC7 | Todos los errores se devuelven en JSON | T5, T6 |

## Tareas

- [x] T1 — Contact (modelo)
  - `app/general/contacts/contact.py`: entidad que no puede existir con datos inválidos
  - `app/general/contacts/exceptions.py`: errores del dominio
  - Contrato:
    - `Contact(nombre: str, email: str, telefono: str, id: Optional[int])` — `ContactValidationError`
    - `Contact.from_dict(data: Mapping[str, Any]) -> Contact` — `ContactValidationError`
    - `Contact.to_dict() -> dict[str, Any]`
  - Cubre: AC3, AC4, AC6
- [x] T2 — ContactRepository (interfaz)
  - `app/general/contacts/repositorio.py`: lo que el dominio necesita del almacenamiento
  - Contrato:
    - `get_all() -> List[Contact]`
    - `get_by_id(contact_id: int) -> Optional[Contact]`
    - `create(contact: Contact) -> Contact`
    - `update(contact: Contact) -> Contact`
    - `delete(contact_id: int) -> bool`
  - Cubre: AC1, AC2, AC3, AC4, AC5
- [x] T3 — ContactService (servicio)
  - `app/general/contacts/service.py`: casos de uso, sin Flask
  - Contrato:
    - `ContactService.list_contacts() -> List[Contact]`
    - `ContactService.get_contact(contact_id: int) -> Contact` — `ContactNotFoundError`
    - `ContactService.create_contact(data) -> Contact` — `ContactValidationError`
    - `ContactService.replace_contact(contact_id: int, data) -> Contact` — ambas
    - `ContactService.modify_contact(contact_id: int, data) -> Contact` — ambas
    - `ContactService.delete_contact(contact_id: int) -> None` — `ContactNotFoundError`
  - Cubre: AC1, AC2, AC3, AC4, AC5
- [x] T4 — Repositorios (datos)
  - `app/datos/contacts/memoria.py`: en memoria
  - `app/datos/contacts/persistidor_json.py`: en un archivo JSON
  - `app/datos/contacts/mapper.py`: contacto ↔ fila
  - Contrato:
    - los de `ContactRepository`
  - Cubre: AC1, AC2, AC3, AC4, AC5
- [x] T5 — API (blueprint)
  - `app/servicios/contacts/api.py`: rutas; recibe el servicio
  - `app/servicios/contacts/errors.py`: excepciones → JSON
  - Contrato:
    - `create_contacts_blueprint(service: ContactService) -> Blueprint`
  - Cubre: AC1, AC2, AC3, AC4, AC5, AC6, AC7
- [x] T6 — Application factory (cableado)
  - `app/__init__.py`: elige el repositorio y une las capas
  - `main.py`: punto de entrada
  - Contrato: ninguno — solo cableado
  - Cubre: AC7

## Dependencias e integración

| Elemento | ¿Existe? | Acción |
|---|---|---|
| Aplicación Flask | no | crear |

**Historias bloqueantes:** ninguna  
**Librerías nuevas:** `Flask`
