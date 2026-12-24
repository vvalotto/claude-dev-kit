"""Port PublicadorEventos del BC Reservas."""

from abc import ABC, abstractmethod

from reservas.domain.events.reserva_creada import ReservaCreada


class PublicadorEventos(ABC):
    """Contrato para dar a conocer los DomainEvents ya persistidos."""

    @abstractmethod
    def publicar(self, evento: ReservaCreada) -> None:
        """Publica un evento de dominio."""
