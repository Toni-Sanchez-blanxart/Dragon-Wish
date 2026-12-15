"""Importació del catàleg de skins: CSV -> JSON i arxivat del CSV ja processat."""
from pathlib import Path

from dragonwish.files.carpetes import moure_fitxer
from dragonwish.files.conversio import convertir_skins_csv_a_json


def importar_skins(carpeta_import="import", carpeta_dades="data"):
    """Si hi ha import/skins.csv el converteix a data/skins.json i el mou a import/processats/.
    Retorna el nombre de skins importades (0 si no hi havia res per importar)."""
    csv_origen = Path(carpeta_import) / "skins.csv"
    if not csv_origen.is_file():
        return 0
    skins = convertir_skins_csv_a_json(csv_origen, Path(carpeta_dades) / "skins.json")
    moure_fitxer(csv_origen, Path(carpeta_import) / "processats")
    return len(skins)
