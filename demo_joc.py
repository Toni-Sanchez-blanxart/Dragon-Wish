"""Un bot senzill juga una partida sencera i s'imprimeix el tauler. Executa: python demo_joc.py"""
import random

from dragonwish.game.bot import jugar_automaticament
from dragonwish.game.estat import EstatJoc
from dragonwish.game.text import dibuixar_text


def main():
    estat = jugar_automaticament(EstatJoc(columnes=12, files=8, rng=random.Random(7)))
    print(dibuixar_text(estat))
    print()
    print(f"Resultat: {estat.resum()}")


if __name__ == "__main__":
    main()
