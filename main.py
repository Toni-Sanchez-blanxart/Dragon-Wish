import logging
import sys

from dragonwish.files.errors import ErrorFitxer
from dragonwish.files.repositori import RepositoriFitxers
from dragonwish.model.models import Usuari


def main():
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
    repo = RepositoriFitxers("data")
    print("Dragon Wish - primera fase (fitxers)")
    try:
        config = repo.carregar_config()
        usuari = repo.carregar_usuari() or Usuari(nom="toni")
        print(f"Mapa {config.columnes}x{config.files}. Jugador: {usuari.nom} ({usuari.monedes} monedes)")

        # Demostració: cada execució afegeix una partida i es recupera en la següent.
        partida = repo.afegir_partida(usuari.nom, puntuacio=120, boles=12, durada=45)
        usuari.monedes += partida.puntuacio // config.punts_per_moneda
        repo.desar_usuari(usuari)

        total = len(repo.carregar_partides())
        print(f"Partida #{partida.id} desada. Monedes: {usuari.monedes}. Partides desades: {total}")
    except ErrorFitxer as e:
        print(f"[ERROR] {e}")
        print("El joc no pot continuar amb aquestes dades. Revisa la carpeta data/.")
        sys.exit(1)


if __name__ == "__main__":
    main()
