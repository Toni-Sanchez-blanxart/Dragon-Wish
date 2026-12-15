"""Gestió de carpetes i fitxers: crear, copiar, moure i esborrar."""
import shutil
from datetime import datetime
from pathlib import Path

from dragonwish.files.errors import ErrorFitxer, FitxerNoExisteix


def crear_carpetes(*carpetes):
    """Crea les carpetes que calguin (i les seves pares). No falla si ja existeixen."""
    try:
        for c in carpetes:
            Path(c).mkdir(parents=True, exist_ok=True)
    except PermissionError:
        raise ErrorFitxer(f"No hi ha permisos per crear la carpeta {c}.") from None
    except OSError as e:
        raise ErrorFitxer(f"No s'ha pogut crear la carpeta {c}: {e.strerror}") from None


def copiar_seguretat(carpeta_dades, carpeta_backup):
    """Copia tots els .json de la carpeta de dades a una subcarpeta nova de backup
    amb la data i l'hora. Retorna la carpeta creada (o None si no hi havia res a copiar)."""
    origen = Path(carpeta_dades)
    fitxers = sorted(origen.glob("*.json")) if origen.exists() else []
    if not fitxers:
        return None
    desti = Path(carpeta_backup) / datetime.now().strftime("%Y%m%d-%H%M%S")
    try:
        desti.mkdir(parents=True, exist_ok=False)
        for f in fitxers:
            shutil.copy2(f, desti / f.name)
    except FileExistsError:
        desti = desti.with_name(desti.name + "-b")  # dues còpies en el mateix segon
        desti.mkdir(parents=True, exist_ok=True)
        for f in fitxers:
            shutil.copy2(f, desti / f.name)
    except PermissionError:
        raise ErrorFitxer(f"No hi ha permisos per fer la còpia de seguretat a {desti}.") from None
    except OSError as e:
        raise ErrorFitxer(f"No s'ha pogut fer la còpia de seguretat: {e.strerror}") from None
    return desti


def copiar_fitxer(origen, desti):
    """Copia un fitxer. Crea la carpeta de destí si cal."""
    origen, desti = Path(origen), Path(desti)
    if not origen.is_file():
        raise FitxerNoExisteix(f"El fitxer no existeix: {origen}")
    try:
        desti.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origen, desti)
    except PermissionError:
        raise ErrorFitxer(f"No hi ha permisos per copiar {origen} a {desti}.") from None
    except OSError as e:
        raise ErrorFitxer(f"No s'ha pogut copiar {origen}: {e.strerror}") from None
    return desti


def moure_fitxer(origen, carpeta_desti):
    """Mou un fitxer a una carpeta. Si ja hi ha un fitxer amb aquest nom, afegeix la data
    al nom perquè no se sobreescrigui. Retorna la nova ruta."""
    origen, carpeta_desti = Path(origen), Path(carpeta_desti)
    if not origen.is_file():
        raise FitxerNoExisteix(f"El fitxer no existeix: {origen}")
    desti = carpeta_desti / origen.name
    if desti.exists():
        marca = datetime.now().strftime("%Y%m%d-%H%M%S")
        desti = carpeta_desti / f"{origen.stem}-{marca}{origen.suffix}"
    try:
        carpeta_desti.mkdir(parents=True, exist_ok=True)
        return Path(shutil.move(str(origen), str(desti)))
    except PermissionError:
        raise ErrorFitxer(f"No hi ha permisos per moure {origen} a {carpeta_desti}.") from None
    except OSError as e:
        raise ErrorFitxer(f"No s'ha pogut moure {origen}: {e.strerror}") from None


def esborrar_copies_antigues(carpeta_backup, mantenir=3):
    """Esborra les còpies de seguretat més antigues i en deixa només les `mantenir` últimes.
    Retorna la llista de carpetes esborrades."""
    carpeta = Path(carpeta_backup)
    if not carpeta.exists():
        return []
    copies = sorted(c for c in carpeta.iterdir() if c.is_dir())  # el nom és la data: ordre cronològic
    sobrants = copies[:-mantenir] if mantenir > 0 else copies
    esborrades = []
    for c in sobrants:
        try:
            shutil.rmtree(c)
        except PermissionError:
            raise ErrorFitxer(f"No hi ha permisos per esborrar {c}.") from None
        except OSError as e:
            raise ErrorFitxer(f"No s'ha pogut esborrar {c}: {e.strerror}") from None
        esborrades.append(c)
    return esborrades
