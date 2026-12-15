import logging
import sys

from dragonwish.files.carpetes import (crear_carpetes, copiar_fitxer, copiar_seguretat,
                                       esborrar_copies_antigues)
from dragonwish.files.errors import ErrorFitxer
from dragonwish.files.importador import importar_skins
from dragonwish.files.repositori import RepositoriFitxers
from dragonwish.model.models import Usuari


def preparar_dades():
    """Crea les carpetes, fa la còpia de seguretat i importa el catàleg de skins la primera vegada."""
    crear_carpetes("data", "backup", "import")
    copia = copiar_seguretat("data", "backup")
    if copia:
        print(f"Còpia de seguretat feta a {copia}")
    for esborrada in esborrar_copies_antigues("backup", mantenir=3):
        print(f"Còpia antiga esborrada: {esborrada}")
    if not (RepositoriFitxers("data").carpeta / "skins.json").exists():
        copiar_fitxer("exemples/skins.csv", "import/skins.csv")  # simula que ens arriba un CSV nou
        print(f"Skins importades des del CSV: {importar_skins('import', 'data')}")


def main():
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
    print("Dragon Wish - primera fase (fitxers)")
    try:
        preparar_dades()
        repo = RepositoriFitxers("data")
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
        print("El joc no pot continuar amb aquestes dades. Revisa les carpetes data/, import/ i backup/.")
        sys.exit(1)


if __name__ == "__main__":
    main()
