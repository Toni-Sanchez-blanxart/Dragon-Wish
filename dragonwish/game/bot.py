"""Un jugador automàtic molt simple: serveix per provar el joc sense interfície."""
from dragonwish.game.direccio import Direccio, Posicio
from dragonwish.game.estat import EstatJoc


def triar_direccio(estat: EstatJoc) -> Direccio:
    """Va cap a la bola evitant xocar de seguida."""
    cap = estat.serp[0]
    candidates = []
    for d in Direccio:
        if d.es_oposada(estat.direccio):
            continue
        nou = Posicio(cap.x + d.dx, cap.y + d.dy)
        dins = 0 <= nou.x < estat.columnes and 0 <= nou.y < estat.files
        if dins and nou not in estat.serp[:-1]:
            distancia = abs(nou.x - estat.bola.x) + abs(nou.y - estat.bola.y)
            candidates.append((distancia, d))
    return min(candidates, key=lambda c: c[0])[1] if candidates else estat.direccio


def jugar_automaticament(estat: EstatJoc, max_passos: int = 5000) -> EstatJoc:
    """Fa jugar el bot fins que la partida acaba (o fins al màxim de passos)."""
    passos = 0
    while not estat.acabada and passos < max_passos:
        estat.canviar_direccio(triar_direccio(estat))
        estat.avancar()
        passos += 1
    return estat
