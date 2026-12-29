import logging
import sys

from dragonwish.files.carpetes import (crear_carpetes, copiar_fitxer, copiar_seguretat,
                                       esborrar_copies_antigues)
from dragonwish.files.conversio import carregar_skins
from dragonwish.files.errors import ErrorFitxer
from dragonwish.files.importador import importar_skins
from dragonwish.files.repositori import RepositoriFitxers
from dragonwish.game.bot import jugar_automaticament
from dragonwish.game.estat import EstatJoc, interval_ms
from dragonwish.model.models import Usuari
from dragonwish.service.partida_service import acabar_partida, ranking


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
        skins = carregar_skins(repo.carpeta / "skins.json")
        usuari = repo.carregar_usuari() or Usuari(nom="toni")
        skin_activa = next((s.nom for s in skins if s.id == usuari.skin_activa_id), "?")
        print(f"Jugador: {usuari.nom} | {usuari.monedes} monedes | skin: {skin_activa}")

        # Mentre no hi ha interfície, juga un bot. La interfície cridarà acabar_partida() igual.
        estat = jugar_automaticament(EstatJoc(config.columnes, config.files, config.punts_per_bola))
        durada = estat.ticks * interval_ms(config.velocitat_inicial_ms, estat.boles_menjades) / 1000
        resultat = acabar_partida(repo, config, usuari, estat, durada)

        print(f"Partida #{resultat.partida.id} acabada ({estat.causa}): {estat.puntuacio} punts, "
              f"{estat.boles_menjades} boles, +{resultat.monedes_guanyades} monedes"
              + (" - nou rècord!" if resultat.nou_record else ""))
        print(f"Ara tens {usuari.monedes} monedes.\nRànquing:")
        for i, fila in enumerate(ranking(repo), start=1):
            print(f"  {i}. {fila.usuari:<12} {fila.millor_puntuacio:>5} punts  ({fila.partides} partides)")
    except ErrorFitxer as e:
        print(f"[ERROR] {e}")
        print("El joc no pot continuar amb aquestes dades. Revisa les carpetes data/, import/ i backup/.")
        sys.exit(1)


if __name__ == "__main__":
    main()
