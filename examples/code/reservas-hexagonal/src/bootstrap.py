"""Punto de arranque del BC Reservas: el único lugar que une las capas.

Acá se elige qué implementación concreta recibe cada handler. Ningún otro
módulo instancia infraestructura.
"""

from datetime import datetime
from typing import Callable
from uuid import uuid4

from fastapi import FastAPI

from reservas.api.router import crear_router
from reservas.application.commands.crear_reserva_handler import CrearReservaHandler
from reservas.application.queries.obtener_reserva_handler import ObtenerReservaHandler
from reservas.infrastructure.events.publicador_eventos_log import PublicadorEventosLog
from reservas.infrastructure.repositories.reserva_repository_memoria import (
    ReservaRepositoryMemoria,
)


def _ahora() -> datetime:
    """Reloj real, con la zona horaria local."""
    return datetime.now().astimezone()


def _nuevo_id() -> str:
    """Identificador nuevo para un aggregate."""
    return str(uuid4())


def crear_app(reloj: Callable[[], datetime] = _ahora) -> FastAPI:
    """Crea la aplicación con sus dependencias reales.

    Args:
        reloj: Fuente de la hora actual; los tests pueden fijarla.
    """
    repository = ReservaRepositoryMemoria()
    crear = CrearReservaHandler(repository, PublicadorEventosLog(), reloj, _nuevo_id)
    obtener = ObtenerReservaHandler(repository)

    app = FastAPI(title="Reservas API", version="1.0.0")
    app.include_router(crear_router(crear, obtener))

    @app.get("/")
    def health() -> dict:
        """Endpoint de salud, usado también como precondición BDD."""
        return {"status": "ok"}

    return app
