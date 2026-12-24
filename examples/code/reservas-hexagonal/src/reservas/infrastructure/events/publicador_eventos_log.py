"""Implementación del Port PublicadorEventos que escribe en el log."""

import logging

from reservas.domain.events.reserva_creada import ReservaCreada
from reservas.domain.ports.publicador_eventos import PublicadorEventos

logger = logging.getLogger(__name__)


class PublicadorEventosLog(PublicadorEventos):
    """Publica cada evento como una línea de log.

    Alcanza para el tutorial; un proyecto real usaría una cola o un bus.
    """

    def publicar(self, evento: ReservaCreada) -> None:
        logger.info("%s: %s", type(evento).__name__, evento)
