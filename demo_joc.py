"""Un bot senzill juga una partida sencera i s'imprimeix el tauler. Executa: python demo_joc.py"""
import random

from dragonwish.game.direccio import Direccio, Posicio
from dragonwish.game.estat import EstatJoc
from dragonwish.game.text import dibuixar_text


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


def main():
    estat = EstatJoc(columnes=12, files=8, rng=random.Random(7))
    passos = 0
    while not estat.acabada and passos < 5000:
        estat.canviar_direccio(triar_direccio(estat))
        estat.avancar()
        passos += 1
    print(dibuixar_text(estat))
    print()
    print(f"Resultat: {estat.resum()}")


if __name__ == "__main__":
    main()
