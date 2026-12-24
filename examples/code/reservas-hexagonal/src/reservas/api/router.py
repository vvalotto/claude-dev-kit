"""ApiRouter del BC Reservas.

Solo importa application/: ni domain/ ni infrastructure/. Traduce el
request HTTP a Command/Query y el resultado de vuelta a response HTTP.
Los handlers llegan armados desde src/bootstrap.py.
"""

from datetime import date, time

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict

from reservas.application.commands.crear_reserva_handler import (
    CrearReservaComando,
    CrearReservaHandler,
    ReservaSolapadaError,
)
from reservas.application.queries.obtener_reserva_handler import (
    ObtenerReservaHandler,
    ObtenerReservaQuery,
    ReservaNoEncontradaError,
)


class CrearReservaRequest(BaseModel):
    """Body de la petición para crear una reserva."""

    recurso_id: str
    fecha: date
    hora_inicio: time
    hora_fin: time
    cliente_nombre: str


class ReservaResponse(BaseModel):
    """Respuesta con los datos de una reserva."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    recurso_id: str
    fecha: date
    hora_inicio: time
    hora_fin: time
    cliente_nombre: str
    estado: str


def crear_router(crear: CrearReservaHandler, obtener: ObtenerReservaHandler) -> APIRouter:
    """Arma las rutas de reservas con los casos de uso recibidos."""
    router = APIRouter(prefix="/reservas", tags=["reservas"])

    @router.post("/", response_model=dict, status_code=201)
    def crear_reserva(request: CrearReservaRequest) -> dict:
        """Crea una nueva reserva."""
        try:
            reserva_id = crear.handle(CrearReservaComando(**request.model_dump()))
        except ReservaSolapadaError as error:
            raise HTTPException(status_code=409, detail=str(error)) from error
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error

        return {"id": reserva_id}

    @router.get("/{reserva_id}", response_model=ReservaResponse)
    def obtener_reserva(reserva_id: str) -> ReservaResponse:
        """Obtiene una reserva por id."""
        try:
            dto = obtener.handle(ObtenerReservaQuery(reserva_id=reserva_id))
        except ReservaNoEncontradaError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error

        return ReservaResponse.model_validate(dto)

    return router
