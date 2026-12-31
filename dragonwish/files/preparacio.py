"""Preparació de les dades abans de començar: carpetes, còpia de seguretat i skins."""
from dragonwish.files.carpetes import (crear_carpetes, copiar_fitxer, copiar_seguretat,
                                       esborrar_copies_antigues)
from dragonwish.files.importador import importar_skins
from dragonwish.files.repositori import RepositoriFitxers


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
