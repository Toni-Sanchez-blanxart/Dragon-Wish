"""Direccions i posicions de la quadrícula."""
from enum import Enum
from typing import NamedTuple


class Posicio(NamedTuple):
    x: int
    y: int


class Direccio(Enum):
    AMUNT = (0, -1)
    AVALL = (0, 1)
    ESQUERRA = (-1, 0)
    DRETA = (1, 0)

    @property
    def dx(self) -> int:
        return self.value[0]

    @property
    def dy(self) -> int:
        return self.value[1]

    def es_oposada(self, altra: "Direccio") -> bool:
        """Cert si anar en aquesta direcció seria girar 180 graus respecte a l'altra."""
        return self.dx + altra.dx == 0 and self.dy + altra.dy == 0
