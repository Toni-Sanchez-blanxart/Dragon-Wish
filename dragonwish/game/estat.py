"""Lògica del Snake (el drac). No depèn de cap interfície: la UI només crida avancar() cada tick
i dibuixa l'estat."""
import random
from collections import deque
from typing import Optional

from dragonwish.game.direccio import Direccio, Posicio

JUGANT = "jugant"
ACABADA = "acabada"      # el jugador ha perdut
VICTORIA = "victoria"    # el drac omple tot el mapa

CAUSA_PARET = "paret"
CAUSA_COS = "cos"
CAUSA_VICTORIA = "victoria"

LONGITUD_INICIAL = 3
MAX_GIRS_EN_CUA = 2  # girs que es poden guardar entre dos ticks (evita perdre tecles ràpides)

# Velocitat: cada ACCELERA_CADA boles l'interval baixa PAS_MS, sense passar de MIN_MS.
ACCELERA_CADA = 5
PAS_MS = 8
MIN_MS = 70


def interval_ms(velocitat_inicial_ms: int, boles_menjades: int) -> int:
    """Mil·lisegons entre moviments: com més boles, més ràpid."""
    return max(MIN_MS, velocitat_inicial_ms - (boles_menjades // ACCELERA_CADA) * PAS_MS)


class EstatJoc:
    def __init__(self, columnes: int = 20, files: int = 20, punts_per_bola: int = 10,
                 rng: Optional[random.Random] = None):
        if columnes < 4 or files < 1:
            raise ValueError("El mapa ha de fer almenys 4 columnes i 1 fila.")
        self.columnes = columnes
        self.files = files
        self.punts_per_bola = punts_per_bola
        self._rng = rng or random.Random()

        cx, cy = columnes // 2, files // 2
        # El cap és el primer element de la llista.
        self.serp = [Posicio(cx - i, cy) for i in range(LONGITUD_INICIAL)]
        self.direccio = Direccio.DRETA
        self._girs = deque()
        self.puntuacio = 0
        self.boles_menjades = 0
        self.ticks = 0
        self.estat = JUGANT
        self.causa = None
        self.bola = self._colocar_bola()

    @property
    def acabada(self) -> bool:
        return self.estat != JUGANT

    def _colocar_bola(self) -> Optional[Posicio]:
        ocupades = set(self.serp)
        lliures = [Posicio(x, y) for x in range(self.columnes) for y in range(self.files)
                   if Posicio(x, y) not in ocupades]
        return self._rng.choice(lliures) if lliures else None

    def canviar_direccio(self, nova: Direccio):
        """Demana girar. S'ignora si és la mateixa direcció o un gir de 180 graus."""
        if self.acabada:
            return
        ultima = self._girs[-1] if self._girs else self.direccio
        if nova == ultima or nova.es_oposada(ultima):
            return
        if len(self._girs) < MAX_GIRS_EN_CUA:
            self._girs.append(nova)

    def avancar(self):
        """Mou el drac una casella. Si xoca, la partida s'acaba."""
        if self.acabada:
            return
        if self._girs:
            self.direccio = self._girs.popleft()

        cap = self.serp[0]
        nou = Posicio(cap.x + self.direccio.dx, cap.y + self.direccio.dy)

        if not (0 <= nou.x < self.columnes and 0 <= nou.y < self.files):
            self._acabar(CAUSA_PARET)
            return

        menja = nou == self.bola
        # Si no menja, la cua es mou i deixa la seva casella lliure: es pot entrar-hi.
        cos = self.serp if menja else self.serp[:-1]
        if nou in cos:
            self._acabar(CAUSA_COS)
            return

        self.serp = [nou] + cos
        self.ticks += 1
        if menja:
            self.puntuacio += self.punts_per_bola
            self.boles_menjades += 1
            self.bola = self._colocar_bola()
            if self.bola is None:
                self.estat = VICTORIA
                self.causa = CAUSA_VICTORIA

    def _acabar(self, causa: str):
        self.estat = ACABADA
        self.causa = causa

    def resum(self) -> dict:
        return {"puntuacio": self.puntuacio, "boles_menjades": self.boles_menjades,
                "ticks": self.ticks, "estat": self.estat, "causa": self.causa}
